# -*- coding: utf-8 -*-
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, request, jsonify, render_template_string, session
from app.user_manager import create_user, find_user_by_email, save_master_resume
from app.job_parser import extract_resume_from_text
from app.email_sender import send_welcome_email
from app.utils import logger
from config.plans import PLANS, FREE_TRIAL
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# ─────────────────────────────────────────────────────────────────────────────
# LOGIQUE CHATBOT (Machine à états)
# ─────────────────────────────────────────────────────────────────────────────

CHATBOT_STATES = {
    "welcome": {
        "message": "👋 Bonjour! Je suis **Ramses**, votre assistant Job Concierge.\n\nJe vais vous aider à configurer votre compte en quelques minutes.\n\nCommençons! Quel est votre **prénom et nom complet**?",
        "next": "ask_email",
        "expect": "name",
    },
    "ask_email": {
        "message": "Parfait! Quelle est votre **adresse email**? (C'est l'adresse depuis laquelle vous transférerez les offres d'emploi)",
        "next": "ask_plan",
        "expect": "email",
    },
    "ask_plan": {
        "message": """Excellent! Choisissez votre plan:

**🆓 ESSAI GRATUIT (7 jours)** — 3 dossiers/jour, CV + Lettre
**💙 BASIC ($149/mois)** — 5 dossiers/jour, CV + Lettre
**💜 PRO ($249/mois)** — 10 dossiers/jour + Messages LinkedIn + Résumé hebdo
**💚 ELITE ($399/mois)** ⭐ POPULAIRE — 15 dossiers/jour + Guide entrevue + Note remerciement
**🏆 VIP ($599/mois)** — 20 dossiers/jour + Support même jour

Tapez: **trial**, **basic**, **pro**, **elite** ou **vip**""",
        "next": "ask_resume",
        "expect": "plan",
    },
    "ask_resume": {
        "message": """Super! Maintenant, partagez votre CV. Vous pouvez:

1. **Coller le texte** de votre CV directement ici
2. Taper **PASSER** pour configurer le CV plus tard

(Plus votre CV est détaillé, meilleures seront les candidatures générées!)""",
        "next": "confirm",
        "expect": "resume",
    },
    "confirm": {
        "message": "✅ Parfait! Votre compte est prêt!\n\n{instructions}",
        "next": "done",
    },
}


def process_chatbot_message(session_data, user_message):
    """Traite un message et retourne la réponse + le nouveau state."""
    state = session_data.get("state", "welcome")
    user_data = session_data.get("user_data", {})

    # Initial
    if state == "welcome" and not user_message:
        return CHATBOT_STATES["welcome"]["message"], "ask_email", user_data

    # Traitement selon l'état actuel
    response = ""
    next_state = state

    if state == "ask_email":
        # L'utilisateur vient de donner son nom
        user_data["name"] = user_message.strip()
        response = CHATBOT_STATES["ask_email"]["message"]
        next_state = "ask_plan"

    elif state == "ask_plan":
        # Valider l'email
        import re
        email = user_message.strip().lower()
        if not re.match(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", email):
            return "⚠️ Email invalide. Veuillez entrer une adresse email valide.", "ask_plan", user_data
        if find_user_by_email(email):
            return "⚠️ Cet email est déjà enregistré. Voulez-vous vous connecter?", "ask_plan", user_data
        user_data["email"] = email
        response = CHATBOT_STATES["ask_plan"]["message"]
        next_state = "ask_resume"

    elif state == "ask_resume":
        # Valider le plan
        plan = user_message.strip().lower()
        valid_plans = ["trial", "basic", "pro", "elite", "vip"]
        if plan not in valid_plans:
            return f"⚠️ Plan invalide. Choisissez parmi: {', '.join(valid_plans)}", "ask_resume", user_data
        user_data["plan"] = plan
        response = CHATBOT_STATES["ask_resume"]["message"]
        next_state = "confirm"

    elif state == "confirm":
        # Traiter le CV
        cv_text = user_message.strip()
        if cv_text.upper() == "PASSER":
            user_data["resume_text"] = None
        else:
            user_data["resume_text"] = cv_text

        # Créer le compte
        name = user_data.get("name", "")
        email = user_data.get("email", "")
        plan = user_data.get("plan", "trial")

        user_id, result = create_user(name, email, plan)

        if not user_id:
            return f"❌ Erreur lors de la création du compte: {result}", "confirm", user_data

        # Traiter le CV si fourni
        if user_data.get("resume_text"):
            try:
                resume_data = extract_resume_from_text(user_data["resume_text"])
                if resume_data:
                    save_master_resume(user_id, resume_data)
            except Exception as e:
                logger.error(f"Erreur extraction CV: {e}")

        # Envoyer email de bienvenue
        profile = {"user_id": user_id, "name": name, "email": email}
        plan_name = PLANS.get(plan, {}).get("name", plan.upper())
        try:
            send_welcome_email(profile, plan_name)
        except Exception as e:
            logger.error(f"Erreur email bienvenue: {e}")

        instructions = f"""**Votre compte est créé!**

📧 **Email enregistré:** {email}
🆔 **Votre ID:** `{user_id}`
📦 **Plan:** {plan_name}

**Configuration du transfert d'emails:**

1. Ouvrez les paramètres de votre messagerie
2. Créez une règle de transfert automatique
3. Transférez les offres d'emploi vers: **mielconsulting55@gmail.com**

**Comment utiliser Job Concierge:**
- Trouvez une offre intéressante
- Transférez-la vers notre adresse email
- Recevez votre dossier complet à **19h** chaque jour!

Besoin d'aide? Répondez ici ou contactez-nous par email. 🚀"""

        response = f"✅ **Bienvenue sur Job Concierge, {name.split()[0]}!**\n\n" + instructions
        next_state = "done"
        user_data["user_id"] = user_id

    else:
        response = "Votre compte est configuré! Comment puis-je vous aider?"
        next_state = "done"

    return response, next_state, user_data


# ─────────────────────────────────────────────────────────────────────────────
# TEMPLATE HTML CHATBOT
# ─────────────────────────────────────────────────────────────────────────────

CHATBOT_TEMPLATE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Job Concierge — Inscription avec Ramses</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: Arial, sans-serif; background: linear-gradient(135deg, #003366 0%, #14B8A6 100%); min-height: 100vh; display: flex; align-items: center; justify-content: center; padding: 20px; }
  .chat-container { width: 100%; max-width: 700px; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.3); display: flex; flex-direction: column; height: 85vh; max-height: 700px; }
  .chat-header { background: linear-gradient(135deg, #003366, #14B8A6); padding: 20px 24px; display: flex; align-items: center; gap: 14px; }
  .avatar { width: 46px; height: 46px; background: rgba(255,255,255,0.2); border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 22px; }
  .chat-header h2 { color: white; font-size: 18px; }
  .chat-header p { color: rgba(255,255,255,0.8); font-size: 12px; margin-top: 2px; }
  .online-dot { width: 8px; height: 8px; background: #4ade80; border-radius: 50%; display: inline-block; margin-right: 4px; }
  .messages { flex: 1; overflow-y: auto; padding: 20px; display: flex; flex-direction: column; gap: 12px; background: #f8fffe; }
  .message { max-width: 80%; padding: 12px 16px; border-radius: 12px; font-size: 14px; line-height: 1.6; }
  .message.bot { background: white; border: 1px solid #e0f2f1; border-radius: 12px 12px 12px 0; box-shadow: 0 2px 6px rgba(0,0,0,0.06); align-self: flex-start; }
  .message.user { background: linear-gradient(135deg, #003366, #14B8A6); color: white; border-radius: 12px 12px 0 12px; align-self: flex-end; }
  .chat-input { padding: 16px 20px; border-top: 1px solid #e0f2f1; display: flex; gap: 10px; background: white; }
  .chat-input input { flex: 1; padding: 12px 16px; border: 2px solid #e0f2f1; border-radius: 25px; font-size: 14px; outline: none; transition: border-color 0.2s; }
  .chat-input input:focus { border-color: #14B8A6; }
  .send-btn { background: linear-gradient(135deg, #003366, #14B8A6); color: white; border: none; border-radius: 50%; width: 46px; height: 46px; cursor: pointer; font-size: 18px; display: flex; align-items: center; justify-content: center; transition: opacity 0.2s; }
  .send-btn:hover { opacity: 0.9; }
  .typing { display: flex; gap: 4px; padding: 12px 16px; background: white; border-radius: 12px; width: fit-content; border: 1px solid #e0f2f1; }
  .typing span { width: 8px; height: 8px; background: #14B8A6; border-radius: 50%; animation: bounce 1.4s infinite; }
  .typing span:nth-child(2) { animation-delay: 0.2s; }
  .typing span:nth-child(3) { animation-delay: 0.4s; }
  @keyframes bounce { 0%, 60%, 100% { transform: translateY(0); } 30% { transform: translateY(-8px); } }
  strong { font-weight: bold; }
  code { background: #f0f0f0; padding: 1px 4px; border-radius: 3px; font-family: monospace; }
</style>
</head>
<body>
<div class="chat-container">
  <div class="chat-header">
    <div class="avatar">🤖</div>
    <div>
      <h2>Ramses — Assistant Job Concierge</h2>
      <p><span class="online-dot"></span>En ligne — Inscription en quelques minutes</p>
    </div>
  </div>
  <div class="messages" id="messages"></div>
  <div class="chat-input">
    <input type="text" id="userInput" placeholder="Tapez votre message..." onkeypress="handleKeyPress(event)">
    <button class="send-btn" onclick="sendMessage()">➤</button>
  </div>
</div>

<script>
  let sessionState = 'welcome';
  let userData = {};

  function formatMessage(text) {
    return text
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/`(.*?)`/g, '<code>$1</code>')
      .replace(/\n/g, '<br>');
  }

  function addMessage(text, isUser) {
    const msgs = document.getElementById('messages');
    const div = document.createElement('div');
    div.className = 'message ' + (isUser ? 'user' : 'bot');
    div.innerHTML = isUser ? text : formatMessage(text);
    msgs.appendChild(div);
    msgs.scrollTop = msgs.scrollHeight;
  }

  function showTyping() {
    const msgs = document.getElementById('messages');
    const div = document.createElement('div');
    div.id = 'typing';
    div.className = 'typing';
    div.innerHTML = '<span></span><span></span><span></span>';
    msgs.appendChild(div);
    msgs.scrollTop = msgs.scrollHeight;
    return div;
  }

  function removeTyping() {
    const t = document.getElementById('typing');
    if (t) t.remove();
  }

  async function sendMessage() {
    const input = document.getElementById('userInput');
    const text = input.value.trim();
    if (!text && sessionState !== 'welcome') return;
    input.value = '';
    if (text) addMessage(text, true);

    const typing = showTyping();
    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, state: sessionState, user_data: userData })
      });
      const data = await res.json();
      removeTyping();
      addMessage(data.response, false);
      sessionState = data.state;
      userData = data.user_data || {};
    } catch(e) {
      removeTyping();
      addMessage("❌ Erreur de connexion. Réessayez.", false);
    }
  }

  function handleKeyPress(e) {
    if (e.key === 'Enter') sendMessage();
  }

  // Message initial
  window.onload = () => { sendMessage(); };
</script>
</body>
</html>"""


@app.route("/")
def chatbot_page():
    return render_template_string(CHATBOT_TEMPLATE)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "")
    state = data.get("state", "welcome")
    user_data = data.get("user_data", {})

    session_data = {"state": state, "user_data": user_data}

    try:
        response, new_state, new_user_data = process_chatbot_message(session_data, user_message)
    except Exception as e:
        logger.error(f"Erreur chatbot: {e}")
        response = "❌ Une erreur s'est produite. Réessayez."
        new_state = state
        new_user_data = user_data

    return jsonify({
        "response": response,
        "state": new_state,
        "user_data": new_user_data,
    })


if __name__ == "__main__":
    print("💬 Chatbot Ramses: http://localhost:5001")
    app.run(debug=True, port=5001)
