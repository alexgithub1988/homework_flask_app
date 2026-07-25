from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import sys
import logging

logging.basicConfig(level=logging.ERROR,
                    handlers=[logging.StreamHandler(sys.stdout)])
app = Flask(__name__)
if os.getenv('SECRET_KEY'):
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
else:
    logging.error('SECRET KEY is not defined')
    raise ValueError('SECRET key is not install in env')



# Database configuration
if os.getenv('POSTGRES_USER') and os.getenv('POSTGRES_PASSWORD'):
    DATABASE_URL = f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_HOST', 'db')}:{os.getenv('POSTGRES_PORT', '5432')}/{os.getenv('POSTGRES_DB', 'homework_db')}"
else:
    logging.error('POSTGRES_USER or POSTGRES_PASSWORD are not defined')
    raise ValueError('bd user or password are not defined in env')
engine = create_engine(DATABASE_URL)
Base = declarative_base()
Session = sessionmaker(bind=engine)

# Note model
class Note(Base):
    __tablename__ = 'notes'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=func.now())

    def __repr__(self):
        return f'Note {self.title}'

# Create tables
Base.metadata.create_all(engine)

# Routes
@app.route('/')
def index():
    try:
        with Session() as session:
            notes = session.query(Note).all()
            return render_template('notes.html', notes=notes)
    except Exception as e:
        logging.error(f'Ошибка {e}')
        flash('Ошибка показа заметок')
        return render_template('notes.html', notes=[])



@app.route('/create', methods=['GET', 'POST'])
def create_note():
    if request.method == 'POST':
        try:
            with Session() as session:
                note = Note(
                    title=request.form['title'] ,
                    content=request.form['content']
                )
                session.add(note)
                session.commit()
                flash('Запись успешно создана!', 'success')
                return redirect(url_for('index'))
        except Exception as e:
            logging.error(f'ошибка {e}')
            flash('Ошибка при записи', 'error')
            return redirect(url_for('create_note'))
    return render_template('create.html')


@app.route('/delete/<int:id>', methods=['POST'])
def delete_note(id):
    try:
        with Session() as session:
            note = session.query(Note).filter_by(id=id).first()
            if note:
                session.delete(note)
                session.commit()
                flash('Запись удалена', 'success')
            else:
                flash('Запись не найдена')
        return redirect(url_for('index'))
    except Exception as e:
        logging.error(f'Ошибка {e}')
        flash('Ошибка удаления', 'error')
        return redirect(url_for('index'))
        
    



@app.route('/notes')
def list_notes():
    try:
        with Session() as session:
            notes = session.query(Note).all()
            return render_template('notes.html',notes=notes)
    except Exception as e:
        logging.error(f'Ошибка {e}')
        flash('Ошибка показа заметок')
        return redirect(url_for('index'))

# Error handler
@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=False)
