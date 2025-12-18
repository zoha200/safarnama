from flask import Blueprint, render_template, request, jsonify,redirect,abort,session, url_for
import os
import google.generativeai as genai
from dotenv import load_dotenv
from .database import Database
from .models import Place,ChatMessage
from bson import ObjectId # type: ignore
from functools import wraps 

load_dotenv()
views = Blueprint('views', __name__)

db = Database()
db.connect()

API_K = os.environ.get('GEMINI_API_KEY')
client=genai.configure(api_key=API_K)
model = genai.GenerativeModel('gemini-pro')

def login_required(f):
    """Decorator to require login for certain routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login_page'))
        return f(*args, **kwargs)
    return decorated_function

@views.route('/')
def index():
    """Redirect to home if logged in, otherwise to login"""
    if 'user_id' in session:
        return redirect(url_for('views.home'))
    return redirect(url_for('auth.login_page'))

@views.route('/home')
@login_required
def home():
    return render_template("home.html")

@views.route('/chatbot')
@login_required
def chatbot():
    return render_template("chatbot.html")

@views.route('/route')
@login_required
def routes():
    key = os.environ.get('API_KEY')
    return render_template("route.html",api_key=key)

@views.route('/places')
@login_required
def places_list():
    """Display list of all places"""
    try:
        places_collection = db.get_collection('places')
        places_data = list(places_collection.find())
        
        
        for place in places_data:
            place['_id'] = str(place['_id'])
        
        return render_template("list.html", places=places_data)
    except Exception as e:
        print(f"Error fetching places: {e}")
        return render_template("list.html", places=[])

@views.route('/places/<slug>')
@login_required
def place_detail(slug):
    """Display detailed information about a specific place"""
    try:
        places_collection = db.get_collection('places')
        place_data = places_collection.find_one({'slug': slug})
        
        if not place_data:
            abort(404)
        
        
        place_data['_id'] = str(place_data['_id'])
        
        return render_template("place.html", place=place_data)
    except Exception as e:
        print(f"Error fetching place details: {e}")
        abort(500)


@views.route('/chat', methods=['POST'])
@login_required
def process_chat():
    try:
        data = request.json
        user_message = data.get('message', '')
        user_id = session.get('user_id')

        if not user_message.strip():
            return jsonify({'error': 'Message cannot be empty'}), 400

        travel_prompt = f"""
        You are a knowledgeable and engaging tour guide, speaking directly to solo travelers through a first-person travel story.

    Write a vivid, first-person narrative (about 100 words) about visiting: {user_message}

    Your tone should be warm, professional, and enthusiastic — like you're guiding someone through the location in person. In your story, include:

    Compelling historical insights — weave in key facts or stories about the place's past in a way that's easy to follow and memorable

    Sensory details — describe the surroundings using sight, sound, scent, and atmosphere

    Personal reflections — moments of awe, curiosity, or quiet realization as a solo traveler

    Helpful travel tips — naturally include practical advice (best times to visit, what to bring, etc.)

    Local highlights or hidden gems — offer a recommendation beyond the main tourist spots

    Keep paragraphs short and clearly separated.
    Maintain an informative tone that still feels immersive and personal, without using overly casual language.
    Send only one complete story per message.
        """
        
        try:
            model = genai.GenerativeModel('gemini-2.0-flash') 
            response = model.generate_content(travel_prompt)
            bot_response = response.text
        except Exception as e:
            print(f"Gemini API error: {e}")
            bot_response = generate_fallback_story(user_message)

        
        chat_message = ChatMessage( # type: ignore
            user_id=user_id,
            message=user_message,
            response=bot_response
        )
        
        chat_collection = db.get_collection('chat_history')
        chat_collection.insert_one(chat_message.to_dict())
        
        return jsonify({'reply': bot_response})

    except Exception as e:
        print(f"Chat processing error: {e}")
        return jsonify({'error': 'Failed to process message'}), 500

@views.route('/chat-history')
@login_required
def get_chat_history():
    """Get chat history for the current user"""
    try:
        user_id = session.get('user_id')
        chat_collection = db.get_collection('chat_history')
        
        
        chat_history = list(chat_collection.find(
            {'user_id': ObjectId(user_id)}
        ).sort('timestamp', -1).limit(50))  
        
        
        for chat in chat_history:
            chat['_id'] = str(chat['_id'])
            chat['user_id'] = str(chat['user_id'])
            if chat.get('timestamp'):
                chat['timestamp'] = chat['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
        
        return jsonify({'chat_history': chat_history})
    
    except Exception as e:
        print(f"Error fetching chat history: {e}")
        return jsonify({'error': 'Failed to fetch chat history'}), 500

@views.route('/clear-chat-history', methods=['POST'])
@login_required
def clear_chat_history():
    """Clear chat history for the current user"""
    try:
        user_id = session.get('user_id')
        chat_collection = db.get_collection('chat_history')
        
        
        result = chat_collection.delete_many({'user_id': ObjectId(user_id)})
        
        return jsonify({
            'success': True,
            'message': f'Cleared {result.deleted_count} chat messages'
        })
    
    except Exception as e:
        print(f"Error clearing chat history: {e}")
        return jsonify({'error': 'Failed to clear chat history'}), 500

def generate_fallback_story(destination):
    """Generate a fallback travel story when Gemini API is unavailable"""
    return f"""
As I step into {destination} for the first time, I'm immediately struck by the unique atmosphere that surrounds me. The morning light casts a golden glow over the landscape, creating a sense of magic and possibility.

Walking through the area, I notice locals going about their daily routines - some offering friendly smiles and nods as our paths cross. The air carries hints of local cuisine and flora, creating a sensory experience unique to this place.

I find a quiet spot to sit and observe, taking in the beauty around me. Solo travel has this wonderful way of heightening your awareness, making every detail more vivid and meaningful.

A friendly local recommends visiting during early morning or late afternoon to avoid crowds. They also point me toward a charming café nearby where I can sample authentic local treats away from the typical tourist spots.

As the day unfolds, I find myself grateful for this moment of discovery and reflection - another rewarding chapter in my solo traveling adventures.
"""


