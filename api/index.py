from flask import Flask, render_template, send_from_directory, request, redirect, url_for, flash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'my_secret_key_12345'

def get_db_connection():
    # For Vercel serverless, use absolute path
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'partners.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def calculate_school_order_cost(products_data):
    """Рассчитывает стоимость заказа канцелярии к началу учебного года
    products_data: список словарей с ключами product_id и quantity
    """
    conn = get_db_connection()
    total_cost = 0
    
    for item in products_data:
        product = conn.execute(
            'SELECT unit_price FROM Product WHERE id = ?',
            (item['product_id'],)
        ).fetchone()
        
        if product:
            total_cost += product['unit_price'] * item['quantity']
    
    conn.close()
    return total_cost

@app.route('/')
def index():
    """Главная страница - список товаров канцелярии"""
    conn = get_db_connection()

    products = conn.execute('''
        SELECT p.*, 
               pt.type_name as product_type_name,
               s.name as supplier_name,
               s.rating as supplier_rating
        FROM Product p 
        LEFT JOIN ProductType pt ON p.product_type_id = pt.id
        LEFT JOIN Supplier s ON p.supplier_id = s.id
        ORDER BY p.product_name
    ''').fetchall()

    conn.close()
    return render_template('index.html', products=products)


@app.route('/suppliers')
def suppliers():
    """Страница списка поставщиков"""
    conn = get_db_connection()
    
    suppliers = conn.execute('''
        SELECT s.*,
               COUNT(DISTINCT p.id) as products_count
        FROM Supplier s
        LEFT JOIN Product p ON s.id = p.supplier_id
        GROUP BY s.id
        ORDER BY s.name
    ''').fetchall()
    
    conn.close()
    return render_template('suppliers.html', suppliers=suppliers)

@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    """Добавление нового товара"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        product_name = request.form.get('product_name', '').strip()
        article = request.form.get('article', '').strip()
        product_type_id = request.form.get('product_type_id')
        supplier_id = request.form.get('supplier_id')
        unit_price = request.form.get('unit_price', '').strip()
        stock_quantity = request.form.get('stock_quantity', '0').strip()
        description = request.form.get('description', '').strip()
        
        # Валидация
        if not product_name or not article or not product_type_id or not supplier_id or not unit_price:
            flash('Заполните все обязательные поля!', 'error')
        else:
            try:
                unit_price = float(unit_price)
                stock_quantity = int(stock_quantity)
                
                # Проверка уникальности артикула
                existing = conn.execute('SELECT id FROM Product WHERE article = ?', (article,)).fetchone()
                if existing:
                    flash('Товар с таким артикулом уже существует!', 'error')
                else:
                    conn.execute('''
                        INSERT INTO Product (product_name, article, product_type_id, supplier_id, 
                                           unit_price, stock_quantity, description)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (product_name, article, product_type_id, supplier_id, unit_price, 
                         stock_quantity, description))
                    conn.commit()
                    flash(f'Товар "{product_name}" успешно добавлен!', 'success')
                    conn.close()
                    return redirect(url_for('index'))
            except ValueError:
                flash('Неверный формат цены или количества на складе!', 'error')
    
    # Получаем типы товаров и поставщиков для формы
    product_types = conn.execute('SELECT * FROM ProductType ORDER BY type_name').fetchall()
    suppliers = conn.execute('SELECT * FROM Supplier ORDER BY name').fetchall()
    
    conn.close()
    return render_template('add_product.html', product_types=product_types, suppliers=suppliers)

@app.route('/product_types')
def product_types():
    """Страница списка типов товаров"""
    conn = get_db_connection()
    
    types = conn.execute('''
        SELECT pt.*,
               COUNT(p.id) as products_count
        FROM ProductType pt
        LEFT JOIN Product p ON pt.id = p.product_type_id
        GROUP BY pt.id
        ORDER BY pt.type_name
    ''').fetchall()
    
    conn.close()
    return render_template('product_types.html', types=types)

@app.route('/calculate_order', methods=['GET', 'POST'])
def calculate_order():
    """Страница расчета стоимости заказа к началу учебного года"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        # Получаем данные из формы
        products_data = []
        total_cost = 0
        
        for key in request.form:
            if key.startswith('quantity_'):
                product_id = int(key.replace('quantity_', ''))
                quantity = int(request.form[key] or 0)
                
                if quantity > 0:
                    product = conn.execute(
                        'SELECT * FROM Product WHERE id = ?',
                        (product_id,)
                    ).fetchone()
                    
                    if product:
                        item_cost = product['unit_price'] * quantity
                        total_cost += item_cost
                        products_data.append({
                            'product': dict(product),
                            'product_id': product_id,
                            'quantity': quantity,
                            'item_cost': item_cost
                        })
        
        conn.close()
        return render_template('calculate_order.html', 
                             products=None, 
                             order_items=products_data, 
                             total_cost=total_cost,
                             calculated=True)
    
    # GET запрос - показываем форму
    products = conn.execute('''
        SELECT p.*, 
               pt.type_name as product_type_name,
               s.name as supplier_name
        FROM Product p 
        LEFT JOIN ProductType pt ON p.product_type_id = pt.id
        LEFT JOIN Supplier s ON p.supplier_id = s.id
        ORDER BY pt.type_name, p.product_name
    ''').fetchall()
    
    conn.close()
    return render_template('calculate_order.html', products=products, calculated=False)

@app.route('/save_order', methods=['POST'])
def save_order():
    """Сохранение заказа в базу данных"""
    try:
        conn = get_db_connection()
        
        # Получаем данные заказа
        customer_name = request.form.get('customer_name', '')
        school_name = request.form.get('school_name', '')
        contact_phone = request.form.get('contact_phone', '')
        notes = request.form.get('notes', '')
        
        # Генерируем номер заказа
        from datetime import datetime
        order_date = datetime.now().strftime('%Y-%m-%d')
        order_number = f"ORD-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        # Получаем данные о товарах из формы
        total_cost = 0
        order_items = []
        
        for key in request.form:
            if key.startswith('item_quantity_'):
                product_id = int(key.replace('item_quantity_', ''))
                quantity = int(request.form[key])
                unit_price = float(request.form[f'item_price_{product_id}'])
                
                item_total = quantity * unit_price
                total_cost += item_total
                
                order_items.append({
                    'product_id': product_id,
                    'quantity': quantity,
                    'unit_price': unit_price,
                    'total_price': item_total
                })
        
        # Сохраняем заказ
        cursor = conn.execute('''
            INSERT INTO SchoolOrder (order_number, order_date, customer_name, school_name, 
                                     contact_phone, total_cost, status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (order_number, order_date, customer_name, school_name, 
              contact_phone, total_cost, 'Новый', notes))
        
        order_id = cursor.lastrowid
        
        # Сохраняем позиции заказа
        for item in order_items:
            conn.execute('''
                INSERT INTO OrderItem (order_id, product_id, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?)
            ''', (order_id, item['product_id'], item['quantity'], 
                  item['unit_price'], item['total_price']))
        
        conn.commit()
        conn.close()
        
        flash(f'Заказ {order_number} успешно сохранен!', 'success')
        return redirect(url_for('view_order', order_id=order_id))
        
    except Exception as e:
        flash(f'Ошибка при сохранении заказа: {str(e)}', 'error')
        return redirect(url_for('calculate_order'))

@app.route('/orders')
def orders_list():
    """Список всех заказов"""
    conn = get_db_connection()
    
    orders = conn.execute('''
        SELECT * FROM SchoolOrder
        ORDER BY created_at DESC
    ''').fetchall()
    
    conn.close()
    return render_template('orders_list.html', orders=orders)

@app.route('/order/<int:order_id>')
def view_order(order_id):
    """Просмотр детальной информации о заказе"""
    conn = get_db_connection()
    
    order = conn.execute('''
        SELECT * FROM SchoolOrder WHERE id = ?
    ''', (order_id,)).fetchone()
    
    if not order:
        flash('Заказ не найден', 'error')
        conn.close()
        return redirect(url_for('orders_list'))
    
    # Получаем позиции заказа
    items = conn.execute('''
        SELECT oi.*, p.product_name, p.article, pt.type_name as product_type_name
        FROM OrderItem oi
        LEFT JOIN Product p ON oi.product_id = p.id
        LEFT JOIN ProductType pt ON p.product_type_id = pt.id
        WHERE oi.order_id = ?
        ORDER BY p.product_name
    ''', (order_id,)).fetchall()
    
    conn.close()
    return render_template('view_order.html', order=order, items=items)

@app.route('/edit_order/<int:order_id>', methods=['GET', 'POST'])
def edit_order(order_id):
    """Редактирование заказа"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        try:
            # Получаем данные из формы
            customer_name = request.form.get('customer_name', '')
            school_name = request.form.get('school_name', '')
            contact_phone = request.form.get('contact_phone', '')
            notes = request.form.get('notes', '')
            
            # Обновляем основную информацию о заказе
            conn.execute('''
                UPDATE SchoolOrder 
                SET customer_name = ?, school_name = ?, contact_phone = ?, notes = ?
                WHERE id = ?
            ''', (customer_name, school_name, contact_phone, notes, order_id))
            
            # Удаляем старые позиции заказа
            conn.execute('DELETE FROM OrderItem WHERE order_id = ?', (order_id,))
            
            # Добавляем новые позиции
            total_cost = 0
            for key in request.form:
                if key.startswith('item_quantity_'):
                    product_id = int(key.replace('item_quantity_', ''))
                    quantity = int(request.form[key] or 0)
                    
                    if quantity > 0:
                        # Получаем актуальную цену товара
                        product = conn.execute(
                            'SELECT unit_price FROM Product WHERE id = ?',
                            (product_id,)
                        ).fetchone()
                        
                        if product:
                            unit_price = product['unit_price']
                            total_price = quantity * unit_price
                            total_cost += total_price
                            
                            conn.execute('''
                                INSERT INTO OrderItem (order_id, product_id, quantity, unit_price, total_price)
                                VALUES (?, ?, ?, ?, ?)
                            ''', (order_id, product_id, quantity, unit_price, total_price))
            
            # Обновляем общую стоимость заказа
            conn.execute('''
                UPDATE SchoolOrder SET total_cost = ? WHERE id = ?
            ''', (total_cost, order_id))
            
            conn.commit()
            conn.close()
            
            flash('Заказ успешно обновлен!', 'success')
            return redirect(url_for('view_order', order_id=order_id))
            
        except Exception as e:
            conn.close()
            flash(f'Ошибка при обновлении заказа: {str(e)}', 'error')
            return redirect(url_for('edit_order', order_id=order_id))
    
    # GET запрос - показываем форму редактирования
    order = conn.execute('''
        SELECT * FROM SchoolOrder WHERE id = ?
    ''', (order_id,)).fetchone()
    
    if not order:
        flash('Заказ не найден', 'error')
        conn.close()
        return redirect(url_for('orders_list'))
    
    # Получаем позиции заказа
    items = conn.execute('''
        SELECT oi.*, p.product_name, p.article
        FROM OrderItem oi
        LEFT JOIN Product p ON oi.product_id = p.id
        WHERE oi.order_id = ?
    ''', (order_id,)).fetchall()
    
    # Получаем все товары для выбора
    products = conn.execute('''
        SELECT p.*, pt.type_name as product_type_name
        FROM Product p
        LEFT JOIN ProductType pt ON p.product_type_id = pt.id
        ORDER BY pt.type_name, p.product_name
    ''').fetchall()
    
    # Создаем словарь с количествами товаров в заказе
    order_quantities = {}
    for item in items:
        order_quantities[item['product_id']] = item['quantity']
    
    conn.close()
    return render_template('edit_order.html', order=order, products=products, order_quantities=order_quantities)

@app.route('/change_order_status/<int:order_id>', methods=['POST'])
def change_order_status(order_id):
    """Изменение статуса заказа"""
    try:
        new_status = request.form.get('status')
        
        if new_status not in ['Новый', 'В обработке', 'Выполнен', 'Отменен']:
            flash('Неверный статус заказа', 'error')
            return redirect(url_for('view_order', order_id=order_id))
        
        conn = get_db_connection()
        conn.execute('''
            UPDATE SchoolOrder SET status = ? WHERE id = ?
        ''', (new_status, order_id))
        conn.commit()
        conn.close()
        
        flash(f'Статус заказа изменен на "{new_status}"', 'success')
        return redirect(url_for('view_order', order_id=order_id))
        
    except Exception as e:
        flash(f'Ошибка при изменении статуса: {str(e)}', 'error')
        return redirect(url_for('view_order', order_id=order_id))

@app.route('/delete_order/<int:order_id>', methods=['POST'])
def delete_order(order_id):
    """Удаление заказа"""
    try:
        conn = get_db_connection()
        
        # Проверяем существование заказа
        order = conn.execute('SELECT * FROM SchoolOrder WHERE id = ?', (order_id,)).fetchone()
        if not order:
            flash('Заказ не найден', 'error')
            conn.close()
            return redirect(url_for('orders_list'))
        
        # Удаляем заказ (позиции удалятся автоматически благодаря ON DELETE CASCADE)
        conn.execute('DELETE FROM SchoolOrder WHERE id = ?', (order_id,))
        conn.commit()
        conn.close()
        
        flash(f'Заказ {order["order_number"]} успешно удален', 'success')
        return redirect(url_for('orders_list'))
        
    except Exception as e:
        flash(f'Ошибка при удалении заказа: {str(e)}', 'error')
        return redirect(url_for('view_order', order_id=order_id))

# ==================== УПРАВЛЕНИЕ ТОВАРАМИ ====================

@app.route('/edit_product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    """Редактирование товара"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        product_name = request.form.get('product_name', '').strip()
        article = request.form.get('article', '').strip()
        product_type_id = request.form.get('product_type_id')
        supplier_id = request.form.get('supplier_id')
        unit_price = request.form.get('unit_price', '').strip()
        stock_quantity = request.form.get('stock_quantity', '0').strip()
        description = request.form.get('description', '').strip()
        
        # Валидация
        if not product_name or not article or not product_type_id or not supplier_id or not unit_price:
            flash('Заполните все обязательные поля!', 'error')
        else:
            try:
                unit_price = float(unit_price)
                stock_quantity = int(stock_quantity)
                
                # Проверка уникальности артикула (кроме текущего товара)
                existing = conn.execute(
                    'SELECT id FROM Product WHERE article = ? AND id != ?', 
                    (article, product_id)
                ).fetchone()
                if existing:
                    flash('Товар с таким артикулом уже существует!', 'error')
                else:
                    conn.execute('''
                        UPDATE Product 
                        SET product_name = ?, article = ?, product_type_id = ?, supplier_id = ?, 
                            unit_price = ?, stock_quantity = ?, description = ?
                        WHERE id = ?
                    ''', (product_name, article, product_type_id, supplier_id, unit_price, 
                         stock_quantity, description, product_id))
                    conn.commit()
                    flash(f'Товар "{product_name}" успешно обновлен!', 'success')
                    conn.close()
                    return redirect(url_for('index'))
            except ValueError:
                flash('Неверный формат цены или количества на складе!', 'error')
    
    # GET запрос - показываем форму редактирования
    product = conn.execute('SELECT * FROM Product WHERE id = ?', (product_id,)).fetchone()
    
    if not product:
        flash('Товар не найден', 'error')
        conn.close()
        return redirect(url_for('index'))
    
    # Получаем типы товаров и поставщиков для формы
    product_types = conn.execute('SELECT * FROM ProductType ORDER BY type_name').fetchall()
    suppliers = conn.execute('SELECT * FROM Supplier ORDER BY name').fetchall()
    
    conn.close()
    return render_template('edit_product.html', product=product, 
                         product_types=product_types, suppliers=suppliers)

@app.route('/delete_product/<int:product_id>', methods=['POST'])
def delete_product(product_id):
    """Удаление товара"""
    try:
        conn = get_db_connection()
        
        # Проверяем существование товара
        product = conn.execute('SELECT * FROM Product WHERE id = ?', (product_id,)).fetchone()
        if not product:
            flash('Товар не найден', 'error')
            conn.close()
            return redirect(url_for('index'))
        
        # Проверяем, не используется ли товар в заказах
        orders = conn.execute(
            'SELECT COUNT(*) as count FROM OrderItem WHERE product_id = ?', 
            (product_id,)
        ).fetchone()
        
        if orders['count'] > 0:
            flash(f'Невозможно удалить товар "{product["product_name"]}", т.к. он используется в заказах!', 'error')
            conn.close()
            return redirect(url_for('index'))
        
        # Удаляем товар
        conn.execute('DELETE FROM Product WHERE id = ?', (product_id,))
        conn.commit()
        conn.close()
        
        flash(f'Товар "{product["product_name"]}" успешно удален', 'success')
        return redirect(url_for('index'))
        
    except Exception as e:
        flash(f'Ошибка при удалении товара: {str(e)}', 'error')
        return redirect(url_for('index'))

# ==================== УПРАВЛЕНИЕ ПОСТАВЩИКАМИ ====================

@app.route('/add_supplier', methods=['GET', 'POST'])
def add_supplier():
    """Добавление нового поставщика"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        contact_person = request.form.get('contact_person', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        inn = request.form.get('inn', '').strip()
        rating = request.form.get('rating', '0').strip()
        
        # Валидация
        if not name:
            flash('Название поставщика обязательно для заполнения!', 'error')
        else:
            try:
                rating = float(rating) if rating else 0.0
                
                # Проверка уникальности ИНН (если указан)
                if inn:
                    existing = conn.execute('SELECT id FROM Supplier WHERE inn = ?', (inn,)).fetchone()
                    if existing:
                        flash('Поставщик с таким ИНН уже существует!', 'error')
                        conn.close()
                        return render_template('add_supplier.html')
                
                conn.execute('''
                    INSERT INTO Supplier (name, contact_person, email, phone, address, inn, rating)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (name, contact_person, email, phone, address, inn or None, rating))
                conn.commit()
                flash(f'Поставщик "{name}" успешно добавлен!', 'success')
                conn.close()
                return redirect(url_for('suppliers'))
            except ValueError:
                flash('Неверный формат рейтинга!', 'error')
    
    conn.close()
    return render_template('add_supplier.html')

@app.route('/edit_supplier/<int:supplier_id>', methods=['GET', 'POST'])
def edit_supplier(supplier_id):
    """Редактирование поставщика"""
    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        contact_person = request.form.get('contact_person', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        inn = request.form.get('inn', '').strip()
        rating = request.form.get('rating', '0').strip()
        
        # Валидация
        if not name:
            flash('Название поставщика обязательно для заполнения!', 'error')
        else:
            try:
                rating = float(rating) if rating else 0.0
                
                # Проверка уникальности ИНН (кроме текущего поставщика)
                if inn:
                    existing = conn.execute(
                        'SELECT id FROM Supplier WHERE inn = ? AND id != ?', 
                        (inn, supplier_id)
                    ).fetchone()
                    if existing:
                        flash('Поставщик с таким ИНН уже существует!', 'error')
                        conn.close()
                        supplier = conn.execute('SELECT * FROM Supplier WHERE id = ?', (supplier_id,)).fetchone()
                        return render_template('edit_supplier.html', supplier=supplier)
                
                conn.execute('''
                    UPDATE Supplier 
                    SET name = ?, contact_person = ?, email = ?, phone = ?, 
                        address = ?, inn = ?, rating = ?
                    WHERE id = ?
                ''', (name, contact_person, email, phone, address, inn or None, rating, supplier_id))
                conn.commit()
                flash(f'Поставщик "{name}" успешно обновлен!', 'success')
                conn.close()
                return redirect(url_for('suppliers'))
            except ValueError:
                flash('Неверный формат рейтинга!', 'error')
    
    # GET запрос - показываем форму редактирования
    supplier = conn.execute('SELECT * FROM Supplier WHERE id = ?', (supplier_id,)).fetchone()
    
    if not supplier:
        flash('Поставщик не найден', 'error')
        conn.close()
        return redirect(url_for('suppliers'))
    
    conn.close()
    return render_template('edit_supplier.html', supplier=supplier)

@app.route('/delete_supplier/<int:supplier_id>', methods=['POST'])
def delete_supplier(supplier_id):
    """Удаление поставщика"""
    try:
        conn = get_db_connection()
        
        # Проверяем существование поставщика
        supplier = conn.execute('SELECT * FROM Supplier WHERE id = ?', (supplier_id,)).fetchone()
        if not supplier:
            flash('Поставщик не найден', 'error')
            conn.close()
            return redirect(url_for('suppliers'))
        
        # Проверяем, не используется ли поставщик в товарах
        products = conn.execute(
            'SELECT COUNT(*) as count FROM Product WHERE supplier_id = ?', 
            (supplier_id,)
        ).fetchone()
        
        if products['count'] > 0:
            flash(f'Невозможно удалить поставщика "{supplier["name"]}", т.к. у него есть товары в каталоге!', 'error')
            conn.close()
            return redirect(url_for('suppliers'))
        
        # Удаляем поставщика
        conn.execute('DELETE FROM Supplier WHERE id = ?', (supplier_id,))
        conn.commit()
        conn.close()
        
        flash(f'Поставщик "{supplier["name"]}" успешно удален', 'success')
        return redirect(url_for('suppliers'))
        
    except Exception as e:
        flash(f'Ошибка при удалении поставщика: {str(e)}', 'error')
        return redirect(url_for('suppliers'))




@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static'),
                               'favicon.ico', mimetype='image/vnd.microsoft.icon')


@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(app.root_path + '/static', filename)


# Export the app for Vercel
# The app variable will be used by Vercel's WSGI handler

if __name__ == '__main__':
    app.run(debug=True, port=5057)
