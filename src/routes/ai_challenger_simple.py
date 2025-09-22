from flask import Blueprint, request, jsonify
import random

ai_challenger_bp = Blueprint('ai_challenger', __name__)

# AI反駁策略庫
AI_RESPONSES = {
    'skeptical': [
        "這個想法聽起來不太實際，你確定這真的可行嗎？",
        "我覺得你沒有考慮到所有的風險因素。",
        "這種方法以前就有人試過了，結果都不太好。",
        "你的論據缺乏足夠的證據支持。",
        "我認為你過於樂觀了，現實往往比想像中複雜。",
        "你有沒有考慮過競爭對手的反應？",
        "這個市場真的有你想像的那麼大嗎？",
        "你的資金規劃看起來不太充足。",
        "但是你有實際的執行經驗嗎？",
        "這個時機點真的合適嗎？"
    ],
    'pessimistic': [
        "這絕對不會成功的，你在浪費時間。",
        "失敗的機率太高了，不值得嘗試。",
        "你根本沒有足夠的資源來實現這個目標。",
        "這個計劃有太多漏洞，注定會失敗。",
        "我見過太多類似的失敗案例了。",
        "經濟環境這麼差，現在不是好時機。",
        "你的經驗不足以應對這樣的挑戰。",
        "投資者不會對這種項目感興趣的。",
        "市場已經飽和了，沒有機會了。",
        "你想得太簡單了，現實會讓你失望的。"
    ],
    'logical': [
        "從邏輯角度來看，你的推理有明顯的缺陷。",
        "數據不支持你的結論。",
        "你的假設缺乏科學依據。",
        "這個方案在經濟效益上不合理。",
        "你忽略了重要的變數和限制條件。",
        "你的成本效益分析在哪裡？",
        "這個ROI計算方式有問題。",
        "你沒有提供可驗證的數據來源。",
        "你的論證缺乏邏輯一致性。",
        "這些數字看起來不太可信。"
    ]
}

# 說服關鍵詞
PERSUASIVE_KEYWORDS = [
    '數據', '證據', '研究', '分析', '計劃', '策略', '經驗', '成功案例', 
    '市場', '需求', '調查', '統計', '報告', '專家', '學者', '實驗',
    '測試', '驗證', '評估', '預測', '趨勢', '機會', '優勢', '競爭力',
    '創新', '技術', '效率', '成本', '收益', '投資', '回報', '風險管理',
    '用戶', '客戶', '目標', '解決方案', '價值', '利潤', '增長', '擴展'
]

def calculate_persuasion_score(message):
    """計算說服分數"""
    score = 0
    message_lower = message.lower()
    
    # 基於關鍵詞的分數
    for keyword in PERSUASIVE_KEYWORDS:
        if keyword in message:
            score += 10
    
    # 基於訊息長度的額外分數
    if len(message) > 50:
        score += 5
    if len(message) > 100:
        score += 10
    
    # 基於具體數字的分數
    import re
    numbers = re.findall(r'\d+', message)
    if numbers:
        score += len(numbers) * 5
    
    # 基於專業詞彙的分數
    professional_terms = ['ROI', 'KPI', 'MVP', 'B2B', 'B2C', 'SaaS', 'API', '營收', '毛利', '淨利']
    for term in professional_terms:
        if term in message:
            score += 15
    
    return min(score, 50)  # 單次最高50分

def generate_smart_response(user_message, ai_personality, conversation_count):
    """生成智能回應"""
    responses = AI_RESPONSES.get(ai_personality, AI_RESPONSES['skeptical'])
    
    # 根據對話輪數調整回應策略
    if conversation_count <= 2:
        # 初期：基本質疑
        return random.choice(responses[:5])
    elif conversation_count <= 4:
        # 中期：更具體的質疑
        return random.choice(responses[3:8])
    else:
        # 後期：深度質疑
        return random.choice(responses[5:])

@ai_challenger_bp.route('/chat', methods=['POST'])
def chat():
    """處理聊天請求"""
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        ai_personality = data.get('personality', 'skeptical')
        conversation_history = data.get('conversation_history', [])
        
        if not user_message:
            return jsonify({'error': '訊息不能為空'}), 400
        
        # 計算說服分數
        persuasion_points = calculate_persuasion_score(user_message)
        
        # 計算對話輪數
        conversation_count = len([msg for msg in conversation_history if msg.get('type') == 'user'])
        
        # 生成AI回應
        ai_response = generate_smart_response(user_message, ai_personality, conversation_count)
        
        return jsonify({
            'ai_response': ai_response,
            'persuasion_points': persuasion_points,
            'success': True
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ai_challenger_bp.route('/challenges', methods=['GET'])
def get_challenges():
    """獲取挑戰列表"""
    challenges = [
        {
            "id": 1,
            "topic": "創業想法",
            "description": "說服AI你的創業想法值得投資",
            "ai_personality": "skeptical",
            "win_condition": "提出具體的市場分析和可行性計劃"
        },
        {
            "id": 2,
            "topic": "職涯轉換",
            "description": "說服AI你應該轉換職業跑道",
            "ai_personality": "pessimistic",
            "win_condition": "展現充分的準備和決心"
        },
        {
            "id": 3,
            "topic": "投資決策",
            "description": "說服AI某項投資是明智的選擇",
            "ai_personality": "logical",
            "win_condition": "提供詳細的數據分析和風險評估"
        }
    ]
    
    return jsonify({
        'challenges': challenges,
        'success': True
    })

@ai_challenger_bp.route('/health', methods=['GET'])
def health_check():
    """健康檢查端點"""
    return jsonify({
        'status': 'healthy',
        'message': 'AI Challenger API is running'
    })

