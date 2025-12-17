from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models import Post
from app.forms import PostForm
import boto3
from botocore.exceptions import NoCredentialsError
from config import Config
import os
from werkzeug.utils import secure_filename

main = Blueprint('main', __name__)

# Вспомогательная функция для загрузки в Yandex Object Storage
def upload_to_yandex_storage(file, filename):
    """Загрузка файла в Yandex Object Storage"""
    if not file or not filename:
        return None
    
    try:
        session = boto3.session.Session()
        s3 = session.client(
            service_name='s3',
            endpoint_url=Config.YC_ENDPOINT_URL,
            aws_access_key_id=Config.YC_ACCESS_KEY_ID,
            aws_secret_access_key=Config.YC_SECRET_ACCESS_KEY
        )
        
        # Для локальной разработки - сохраняем локально
        if not Config.YC_ACCESS_KEY_ID:
            local_path = os.path.join('static', 'uploads', filename)
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            file.save(local_path)
            return f'/static/uploads/{filename}'
        
        # Для продакшена - загружаем в Yandex Cloud
        s3.upload_fileobj(
            file,
            Config.YC_BUCKET_NAME,
            filename,
            ExtraArgs={'ACL': 'public-read'}
        )
        
        return f"{Config.YC_ENDPOINT_URL}/{Config.YC_BUCKET_NAME}/{filename}"
    
    except NoCredentialsError:
        flash('Ошибка доступа к Object Storage', 'danger')
        return None

# READ: Главная страница со списком всех постов
@main.route('/')
def index():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return render_template('index.html', posts=posts)

# READ: Просмотр одного поста
@main.route('/post/<int:id>')
def view_post(id):
    post = Post.query.get_or_404(id)
    return render_template('post.html', post=post)

# CREATE: Создание нового поста
@main.route('/create', methods=['GET', 'POST'])
def create_post():
    form = PostForm()
    
    if form.validate_on_submit():
        post = Post(
            title=form.title.data,
            content=form.content.data
        )
        
        # Обработка загрузки изображения
        image = request.files.get('image')
        if image and image.filename:
            filename = secure_filename(image.filename)
            image_url = upload_to_yandex_storage(image, filename)
            if image_url:
                post.image_url = image_url
        
        db.session.add(post)
        db.session.commit()
        
        flash('Пост успешно создан!', 'success')
        return redirect(url_for('main.index'))
    
    return render_template('create.html', form=form)

# UPDATE: Редактирование поста
@main.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_post(id):
    post = Post.query.get_or_404(id)
    form = PostForm(obj=post)
    
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        
        # Обработка новой загрузки изображения
        image = request.files.get('image')
        if image and image.filename:
            filename = secure_filename(image.filename)
            image_url = upload_to_yandex_storage(image, filename)
            if image_url:
                post.image_url = image_url
        
        db.session.commit()
        flash('Пост успешно обновлен!', 'success')
        return redirect(url_for('main.view_post', id=post.id))
    
    return render_template('edit.html', form=form, post=post)

# DELETE: Удаление поста
@main.route('/delete/<int:id>', methods=['GET', 'POST'])
def delete_post(id):
    post = Post.query.get_or_404(id)
    
    if request.method == 'POST':
        db.session.delete(post)
        db.session.commit()
        flash('Пост успешно удален!', 'success')
        return redirect(url_for('main.index'))
    
    return render_template('delete.html', post=post)