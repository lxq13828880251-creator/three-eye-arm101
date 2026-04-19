
import requests
import json
from config import Config

class DoubaoAPI:
    def __init__(self):
        self.api_key = Config.DOUBAO_API_KEY
        self.api_url = Config.DOUBAO_API_URL
        self.headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.api_key}'
        }
    
    def chat(self, messages, model='ep-20241203164028-9z4g7', temperature=0.7, max_tokens=2000):
        payload = {
            'model': model,
            'messages': messages,
            'temperature': temperature,
            'max_tokens': max_tokens
        }
        
        try:
            response = requests.post(self.api_url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            if Config.DEBUG_MODE:
                print(f'豆包 API 响应: {json.dumps(result, ensure_ascii=False, indent=2)}')
            
            if 'choices' in result and len(result['choices']) > 0:
                return result['choices'][0]['message']['content']
            else:
                return None
                
        except Exception as e:
            print(f'豆包 API 调用错误: {e}')
            return None
    
    def analyze_image(self, image_base64, prompt='请描述这张图片中的内容'):
        messages = [
            {
                'role': 'user',
                'content': [
                    {'type': 'text', 'text': prompt},
                    {'type': 'image_url', 'image_url': {'url': f'data:image/jpeg;base64,{image_base64}'}}
                ]
            }
        ]
        return self.chat(messages)
    
    def recognize_speech(self, text, context=''):
        prompt = f'''请将以下语音识别结果解析为机械手控制指令。
上下文信息：{context}
语音内容：{text}

请用 JSON 格式返回，包含以下字段：
- action: 动作类型（move, grasp, release, rotate, stop）
- target: 目标位置或物体
- speed: 速度（可选）
- angle: 角度（可选）

只返回 JSON，不要其他内容。'''
        
        messages = [{'role': 'user', 'content': prompt}]
        result = self.chat(messages)
        
        try:
            if result:
                return json.loads(result)
        except Exception as e:
            print(f'解析指令失败: {e}')
        
        return None
