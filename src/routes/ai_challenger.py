from flask import Blueprint, request, jsonify
import random
import openai
import os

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
        "你的資金規劃看起來不太充足。"
    ],
    'pessimistic': [
        "這絕對不會成功的，你在浪費時間。",
        "失敗的機率太高了，不值得嘗試。",
        "你根本沒有足夠的資源來實現這個目標。",
        "這個計劃有太多漏洞，注定會失敗。",
        "我見過太多類似的失敗案例了。",
        "經濟環境這麼差，現在不是好時機。",
        "你的經驗不足以應對這樣的挑戰。",
        "投資者不會對這種項目感興趣的。"
    ],
    'logical': [
        "從邏輯角度來看，你的推理有明顯的缺陷。",
        "數據不支持你的結論。",
        "你的假設缺乏科學依據。",
        "這個方案在經濟效益上不合理。",
        "你忽略了重要的變數和限制條件。",
        "你的成本效益分析在哪裡？",
        "這個ROI計算方式有問題。",
        "你沒有提供可驗證的數據來源。"
    ]
}

# 說服關鍵詞
PERSUASIVE_KEYWORDS = [
    '數據', '證據', '研究', '分析', '計劃', '策略', '經驗', '成功案例', 
    '市場', '需求', '調查', '統計', '報告', '專家', '學者', '實驗',
    '測試', '驗證', '評估', '預測', '趨勢', '機會', '優勢', '競爭力',
    '創新', '技術', '效率', '成本', '收益', '投資', '回報', '風險管理'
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
        score += 5
    
    # 基於具體數字的分數
    import re
    numbers = re.findall(r'\d+', message)
    if numbers:
        score += len(numbers) * 5
    
    return min(score, 50)  # 單次最高50分

def generate_ai_response_with_openai(user_message, ai_personality, conversation_history):
    """使用OpenAI生成更智能的AI回應"""
    try:
        client = openai.OpenAI()
        
        personality_prompts = {
            'skeptical': "你是一個懷疑型的AI助手，總是質疑用戶的想法，要求更多證據和細節。你會指出潛在的問題和風險。",
            'pessimistic': "你是一個悲觀型的AI助手，總是看到事情的負面，認為計劃會失敗，強調困難和障礙。",
            'logical': "你是一個邏輯型的AI助手，要求嚴格的邏輯推理和數據支持，會指出邏輯漏洞和缺乏證據的地方。"
        }
        
        system_prompt = f"""
        {personality_prompts.get(ai_personality, personality_prompts['skeptical'])}
        
        你的任務是反駁用戶的觀點，但要保持建設性。你的回應應該：
        1. 指出用戶論據的弱點
        2. 提出具體的質疑
        3. 要求更多證據或細節
        4. 保持1-2句話的簡潔回應
        5. 使用繁體中文回應
        
        不要完全否定用戶，而是要求他們提供更強有力的論據。
        """
        
        # 構建對話歷史
        messages = [{"role": "system", "content": system_prompt}]
        
        # 添加最近的對話歷史（最多5輪）
        recent_history = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history
        for msg in recent_history:
            if msg['type'] == 'user':
                messages.append({"role": "user", "content": msg['message']})
            elif msg['type'] == 'ai':
                messages.append({"role": "assistant", "content": msg['message']})
        
        # 添加當前用戶訊息
        messages.append({"role": "user", "content": user_message})
        
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=messages,
            max_tokens=150,
            temperature=0.8
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        print(f"OpenAI API error: {e}")
        # 如果OpenAI API失敗，回退到預設回應
        responses = AI_RESPONSES.get(ai_personality, AI_RESPONSES['skeptical'])
        return random.choice(responses)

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
        
        # 生成AI回應
        ai_response = generate_ai_response_with_openai(
            user_message, 
            ai_personality, 
            conversation_history
        )
        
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

