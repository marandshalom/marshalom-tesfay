from flask import Flask, request
import requests

app = Flask(__name__)

# ⚠️ የራስዎን ቶከን ያስገቡ!
TELEGRAM_TOKEN = "8939570857:AAGkFUIN5IOoON9ZfFJPydi870c_9vKyjrM"
OWNER_CHAT_ID = "1577576513"

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return "Marshalom Bot is running! 🤖"
    
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return "OK"
        
        msg = data['message']
        chat_id = msg['chat']['id']
        user = msg.get('from', {})
        text = msg.get('text', '')
        
        # Forward to owner
        forward_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/forwardMessage"
        requests.post(forward_url, json={
            'chat_id': OWNER_CHAT_ID,
            'from_chat_id': chat_id,
            'message_id': msg['message_id']
        })
        
        # Customer info
        name = user.get('first_name', '')
        if user.get('last_name'):
            name += ' ' + user['last_name']
        username = user.get('username', '')
        user_id = user.get('id', '')
        
        info = f"""👤 አዲስ መልእክት!
ስም: {name}
የተጠቃሚ ስም: @{username if username else 'የለም'}
መታወቂያ: {user_id}
📝: {text}
🔗: tg://user?id={user_id}"""
        
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        requests.post(url, json={'chat_id': OWNER_CHAT_ID, 'text': info})
        
        # Profile photo
        photo_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUserProfilePhotos"
        photo_data = requests.post(photo_url, json={'user_id': user_id, 'limit': 1})
        if photo_data.ok:
            result = photo_data.json().get('result', {})
            if result.get('total_count', 0) > 0:
                photos = result.get('photos', [])
                if photos and len(photos) > 0:
                    file_id = photos[0][-1]['file_id']
                    send_photo_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
                    requests.post(send_photo_url, json={
                        'chat_id': OWNER_CHAT_ID,
                        'photo': file_id,
                        'caption': f"👤 {name}"
                    })
        
        # Reply
        if text == '/start':
            reply = '✨ እንኳን ደህና መጡ! ✨\n📢 https://t.me/cctvcamera2018'
        else:
            reply = '🌟 መልእክትዎ ደርሷል!\n📞 0931 556 590'
        
        requests.post(url, json={'chat_id': chat_id, 'text': reply})
        return "OK"
    except:
        return "OK"