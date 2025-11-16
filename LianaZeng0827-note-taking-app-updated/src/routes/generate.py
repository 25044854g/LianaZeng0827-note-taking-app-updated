from flask import Blueprint, request, jsonify
import re
import random

generate_bp = Blueprint('generate', __name__)

def extract_key_points(text):
    """从文本中提取关键点"""
    # 分割成段落
    paragraphs = text.strip().split('\n')
    # 移除空行
    paragraphs = [p.strip() for p in paragraphs if p.strip()]
    # 提取关键句子（以句号、问号、感叹号结尾的完整句子）
    key_points = []
    for p in paragraphs:
        sentences = re.split(r'[.!?。！？]+', p)
        key_points.extend([s.strip() for s in sentences if len(s.strip()) > 10])
    return key_points[:5]  # 返回最多5个关键点

def analyze_structure(text):
    """分析文本结构"""
    has_lists = bool(re.search(r'[-*•]\s', text))
    has_numbers = bool(re.search(r'\d[.)]\s', text))
    has_sections = bool(re.search(r'\n[A-Za-z\u4e00-\u9fff]+[:：]', text))
    return {
        'has_lists': has_lists,
        'has_numbers': has_numbers,
        'has_sections': has_sections
    }

def extract_topics(text):
    """从文本中提取主题词"""
    # 简单的主题词提取（基于常见标点和换行分割）
    words = re.split(r'[,;.。，；\n]', text)
    topics = [w.strip() for w in words if len(w.strip()) > 2]
    return topics[:3]  # 返回前3个主题词

def suggest_improvements(text, structure):
    """根据文本结构建议改进方向"""
    suggestions = []
    
    if not structure['has_sections']:
        suggestions.append("Add clear section headers to organize content")
    if not structure['has_lists']:
        suggestions.append("Use bullet points to list related items")
    if not structure['has_numbers']:
        suggestions.append("Add numbered points for sequential information")
    
    # 分析文本长度，给出建议
    words = len(text.split())
    if words < 50:
        suggestions.append("Expand your note with more details and examples")
    elif words > 200:
        suggestions.append("Consider breaking down into smaller sections")
    
    return suggestions

def generate_related_questions(topics):
    """根据主题生成相关问题"""
    question_templates = [
        "What are the key benefits of {topic}?",
        "How does {topic} relate to other concepts?",
        "What are the practical applications of {topic}?",
        "What challenges might arise with {topic}?",
        "How can we measure the success of {topic}?",
    ]
    
    questions = []
    for topic in topics:
        template = random.choice(question_templates)
        questions.append(template.format(topic=topic))
    return questions

def generate_structured_content(text):
    """生成结构化的笔记内容"""
    if not text.strip():
        return "Please provide some content to generate structure."

    # 分析文本结构和提取信息
    structure = analyze_structure(text)
    key_points = extract_key_points(text)
    topics = extract_topics(text)
    suggestions = suggest_improvements(text, structure)
    questions = generate_related_questions(topics)
    
    # 生成结构化输出
    output = "# Enhanced Note Structure\n\n"
    
    # 1. 主要要点总结
    output += "## 1. Key Points\n"
    for i, point in enumerate(key_points, 1):
        output += f"* {point}\n"
    output += "\n"
    
    # 2. 主题分析
    output += "## 2. Main Topics\n"
    for topic in topics:
        output += f"* {topic}\n"
    output += "\n"
    
    # 3. 结构分析和建议
    output += "## 3. Structure Analysis\n"
    if not any([structure['has_lists'], structure['has_numbers'], structure['has_sections']]):
        output += "Your note could benefit from better structure. Consider:\n"
    else:
        output += "Your note shows good structure with:\n"
    for suggestion in suggestions:
        output += f"* {suggestion}\n"
    output += "\n"
    
    # 4. 深入思考问题
    output += "## 4. Questions for Deeper Understanding\n"
    for question in questions:
        output += f"* {question}\n"
    output += "\n"
    
    # 5. 建议的下一步
    output += "## 5. Suggested Next Steps\n"
    output += "* Review and validate the key points\n"
    output += "* Add examples to support main ideas\n"
    output += "* Consider connecting topics to practical applications\n"
    output += "* Add references or external resources\n"
    
    return output

@generate_bp.route('/generate', methods=['POST'])
def generate_note():
    """Generate structured content based on existing note content.

    Expects JSON: {"topic": "existing note content"}
    Returns: {"content": "structured analysis and suggestions"}
    """
    data = request.json or {}
    content = (data.get('topic') or '').strip()

    if not content:
        return jsonify({'error': 'Content is required'}), 400

    generated_content = generate_structured_content(content)
    return jsonify({'content': generated_content})
