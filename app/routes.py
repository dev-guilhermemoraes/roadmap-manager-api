from flask_openapi3 import Tag
from flask import jsonify
from pydantic import BaseModel
from typing import Optional
from .models import get_db

roadmap_tag = Tag(name='Roadmaps', description='Operações com roadmaps')
topic_tag = Tag(name='Topics', description='Operações com tópicos')
subtopic_tag = Tag(name='Subtopics', description='Operações com subtópicos')

class RoadmapInput(BaseModel):
    name: str
    description: Optional[str] = ''

class TopicInput(BaseModel):
    name: str
    status: Optional[str] = 'to learn'
    roadmap_id: int

class TopicStatusInput(BaseModel):
    status: Optional[str] = None
    progress: Optional[int] = None
    comment: Optional[str] = None

class RoadmapPath(BaseModel):
    roadmap_id: int

class TopicPath(BaseModel):
    topic_id: int
    
class SubtopicInput(BaseModel):
    name: str
    topic_id: int

class SubtopicUpdate(BaseModel):
    done: int

class SubtopicPath(BaseModel):
    subtopic_id: int


def register_routes(app):

    @app.get('/', tags=[roadmap_tag])
    def apresentacao():
        """Rota 00 - Apresentação da API"""
        return jsonify({
            'nome': 'Learning Roadmap Manager',
            'objetivo': 'Gerenciar roadmaps de aprendizado e seus tópicos',
            'autor': 'Seu nome aqui'
        }), 200


    @app.post('/roadmap', tags=[roadmap_tag])
    def criar_roadmap(body: RoadmapInput):
        """Rota 01 - Criar um novo roadmap"""
        dados = body.model_dump()
        nome = dados.get('name')
        descricao = dados.get('description', '')

        if not nome:
            return jsonify({'erro': 'Nome é obrigatório'}), 400

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO roadmaps (name, description) VALUES (?, ?)',
            (nome, descricao)
        )
        conn.commit()
        novo_id = cursor.lastrowid
        conn.close()

        return jsonify({
            'id': novo_id,
            'name': nome,
            'description': descricao
        }), 201


    @app.get('/roadmaps', tags=[roadmap_tag])
    def buscar_roadmaps():
        """Rota 02 - Buscar todos os roadmaps"""
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM roadmaps')
        roadmaps = cursor.fetchall()
        conn.close()

        return jsonify([{
            'id': r['id'],
            'name': r['name'],
            'description': r['description'],
            'created_at': r['created_at']
        } for r in roadmaps]), 200


    @app.delete('/roadmap/<int:roadmap_id>', tags=[roadmap_tag])
    def deletar_roadmap(path: RoadmapPath):
        """Rota 03 - Deletar um roadmap"""
        roadmap_id = path.roadmap_id
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM roadmaps WHERE id = ?', (roadmap_id,))
        roadmap = cursor.fetchone()

        if not roadmap:
            conn.close()
            return jsonify({'erro': 'Roadmap não encontrado'}), 404

        cursor.execute('DELETE FROM roadmaps WHERE id = ?', (roadmap_id,))
        cursor.execute('DELETE FROM topics WHERE roadmap_id = ?', (roadmap_id,))
        conn.commit()
        conn.close()

        return jsonify({'mensagem': 'Roadmap deletado com sucesso'}), 200


    @app.post('/topic', tags=[topic_tag])
    def criar_topico(body: TopicInput):
        """Rota 04 - Criar um novo tópico"""
        dados = body.model_dump()
        nome = dados.get('name')
        status = dados.get('status', 'to learn')
        roadmap_id = dados.get('roadmap_id')

        if not nome:
            return jsonify({'erro': 'Nome é obrigatório'}), 400

        if not roadmap_id:
            return jsonify({'erro': 'roadmap_id é obrigatório'}), 400

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM roadmaps WHERE id = ?', (roadmap_id,))
        roadmap = cursor.fetchone()

        if not roadmap:
            conn.close()
            return jsonify({'erro': 'Roadmap não encontrado'}), 404

        cursor.execute(
            'INSERT INTO topics (name, status, roadmap_id) VALUES (?, ?, ?)',
            (nome, status, roadmap_id)
        )
        conn.commit()
        novo_id = cursor.lastrowid
        conn.close()

        return jsonify({
            'id': novo_id,
            'name': nome,
            'status': status,
            'roadmap_id': roadmap_id
        }), 201


    @app.get('/topics/<int:roadmap_id>', tags=[topic_tag])
    def buscar_topicos(path: RoadmapPath):
        """Rota 05 - Buscar todos os tópicos de um roadmap"""
        roadmap_id = path.roadmap_id
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM roadmaps WHERE id = ?', (roadmap_id,))
        roadmap = cursor.fetchone()

        if not roadmap:
            conn.close()
            return jsonify({'erro': 'Roadmap não encontrado'}), 404

        cursor.execute('SELECT * FROM topics WHERE roadmap_id = ?', (roadmap_id,))
        topicos = cursor.fetchall()
        conn.close()

        return jsonify([{
            'id': t['id'],
            'name': t['name'],
            'status': t['status'],
            'progress': t['progress'],
            'comment': t['comment'],
            'created_at': t['created_at'],
            'roadmap_id': t['roadmap_id']
        } for t in topicos]), 200


    @app.patch('/topic/<int:topic_id>', tags=[topic_tag])
    def atualizar_topico(path: TopicPath, body: TopicStatusInput):
        """Rota 06 - Atualizar status, progresso e comentário de um tópico"""
        topic_id = path.topic_id
        dados = body.model_dump()

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM topics WHERE id = ?', (topic_id,))
        topico = cursor.fetchone()

        if not topico:
            conn.close()
            return jsonify({'erro': 'Tópico não encontrado'}), 404

        novo_status = dados.get('status') or topico['status']
        novo_progress = dados.get('progress') if dados.get('progress') is not None else topico['progress']
        novo_comment = dados.get('comment') if dados.get('comment') is not None else topico['comment']

        if novo_status not in ['to learn', 'in progress', 'done']:
            return jsonify({'erro': 'Status inválido'}), 400

        cursor.execute(
            'UPDATE topics SET status = ?, progress = ?, comment = ? WHERE id = ?',
            (novo_status, novo_progress, novo_comment, topic_id)
        )
    
        conn.commit()
        conn.close()

        return jsonify({
            'id': topic_id,
            'status': novo_status,
            'progress': novo_progress,
            'comment': novo_comment,
            'mensagem': 'Tópico atualizado com sucesso'
    }), 200


    @app.delete('/topic/<int:topic_id>', tags=[topic_tag])
    def deletar_topico(path: TopicPath):
        """Rota 07 - Deletar um tópico"""
        topic_id = path.topic_id
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM topics WHERE id = ?', (topic_id,))
        topico = cursor.fetchone()

        if not topico:
            conn.close()
            return jsonify({'erro': 'Tópico não encontrado'}), 404

        cursor.execute('DELETE FROM topics WHERE id = ?', (topic_id,))
        conn.commit()
        conn.close()

        return jsonify({'mensagem': 'Tópico deletado com sucesso'}), 200
    
    @app.post('/subtopic', tags=[subtopic_tag])
    def criar_subtopico(body: SubtopicInput):
        """Rota 08 - Criar um novo subtópico"""
        dados = body.model_dump()
        nome = dados.get('name')
        topic_id = dados.get('topic_id')

        if not nome:
            return jsonify({'erro': 'Nome é obrigatório'}), 400

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM topics WHERE id = ?', (topic_id,))
        topico = cursor.fetchone()

        if not topico:
            conn.close()
            return jsonify({'erro': 'Tópico não encontrado'}), 404

        cursor.execute(
            'INSERT INTO subtopics (name, topic_id) VALUES (?, ?)',
            (nome, topic_id)
        )
        conn.commit()
        novo_id = cursor.lastrowid
        conn.close()

        recalcular_progresso(topic_id)

        return jsonify({
            'id': novo_id,
            'name': nome,
            'done': 0,
            'topic_id': topic_id
        }), 201


    @app.get('/subtopics/<int:topic_id>', tags=[subtopic_tag])
    def buscar_subtopicos(path: TopicPath):
        """Rota 09 - Buscar subtópicos de um tópico"""
        topic_id = path.topic_id
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM subtopics WHERE topic_id = ?', (topic_id,))
        subtopicos = cursor.fetchall()
        conn.close()

        return jsonify([{
            'id': s['id'],
            'name': s['name'],
            'done': s['done'],
            'topic_id': s['topic_id']
        } for s in subtopicos]), 200


    @app.patch('/subtopic/<int:subtopic_id>', tags=[subtopic_tag])
    def atualizar_subtopico(path: SubtopicPath, body: SubtopicUpdate):
        """Rota 10 - Marcar subtópico como feito/não feito"""
        subtopic_id = path.subtopic_id
        dados = body.model_dump()
        novo_done = dados.get('done', 0)

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM subtopics WHERE id = ?', (subtopic_id,))
        sub = cursor.fetchone()

        if not sub:
            conn.close()
            return jsonify({'erro': 'Subtópico não encontrado'}), 404

        cursor.execute('UPDATE subtopics SET done = ? WHERE id = ?', (novo_done, subtopic_id))
        conn.commit()
        topic_id = sub['topic_id']
        conn.close()

        recalcular_progresso(topic_id)

        return jsonify({'id': subtopic_id, 'done': novo_done}), 200


    @app.delete('/subtopic/<int:subtopic_id>', tags=[subtopic_tag])
    def deletar_subtopico(path: SubtopicPath):
        """Rota 11 - Deletar um subtópico"""
        subtopic_id = path.subtopic_id
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM subtopics WHERE id = ?', (subtopic_id,))
        sub = cursor.fetchone()

        if not sub:
            conn.close()
            return jsonify({'erro': 'Subtópico não encontrado'}), 404

        topic_id = sub['topic_id']
        cursor.execute('DELETE FROM subtopics WHERE id = ?', (subtopic_id,))
        conn.commit()
        conn.close()

        recalcular_progresso(topic_id)

        return jsonify({'mensagem': 'Subtópico deletado'}), 200
    
    
def recalcular_progresso(topic_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) as total FROM subtopics WHERE topic_id = ?', (topic_id,))
    total = cursor.fetchone()['total']

    if total == 0:
        conn.close()
        return

    cursor.execute('SELECT COUNT(*) as feitos FROM subtopics WHERE topic_id = ? AND done = 1', (topic_id,))
    feitos = cursor.fetchone()['feitos']

    progresso = int((feitos / total) * 100)
    novo_status = 'done' if progresso == 100 else 'in progress' if progresso > 0 else 'to learn'

    cursor.execute(
        'UPDATE topics SET progress = ?, status = ? WHERE id = ?',
        (progresso, novo_status, topic_id)
    )

    conn.commit()
    conn.close()