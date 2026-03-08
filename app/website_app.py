# -*- coding: utf-8 -*-
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, render_template_string, redirect

app = Flask(__name__)

WEBSITE_TEMPLATE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Job Concierge — Automatisez votre recherche d'emploi</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html { scroll-behavior: smooth; }
  body { font-family: Arial, sans-serif; color: #333; line-height: 1.6; }

  /* NAVIGATION */
  nav { position: fixed; top: 0; width: 100%; background: rgba(255,255,255,0.97); backdrop-filter: blur(10px); padding: 0 40px; display: flex; justify-content: space-between; align-items: center; height: 70px; box-shadow: 0 2px 20px rgba(0,0,0,0.08); z-index: 1000; }
  .nav-logo { font-size: 22px; font-weight: bold; color: #003366; }
  .nav-logo span { color: #14B8A6; }
  .nav-links a { color: #555; text-decoration: none; margin-left: 28px; font-size: 14px; font-weight: 500; transition: color 0.2s; }
  .nav-links a:hover { color: #14B8A6; }
  .nav-cta { background: #F97316; color: white !important; padding: 10px 22px; border-radius: 25px; font-weight: bold !important; }
  .nav-cta:hover { background: #ea6c10 !important; color: white !important; }

  /* HERO */
  .hero { background: linear-gradient(135deg, #003366 0%, #0a4a8c 50%, #14B8A6 100%); min-height: 100vh; display: flex; align-items: center; padding: 0 40px; padding-top: 70px; }
  .hero-content { max-width: 1200px; margin: 0 auto; display: grid; grid-template-columns: 1fr 1fr; gap: 60px; align-items: center; width: 100%; }
  .hero-badge { display: inline-block; background: rgba(249,115,22,0.2); color: #F97316; padding: 6px 16px; border-radius: 20px; font-size: 13px; font-weight: bold; border: 1px solid #F97316; margin-bottom: 20px; }
  .hero h1 { color: white; font-size: 48px; line-height: 1.2; margin-bottom: 20px; }
  .hero h1 span { color: #14B8A6; }
  .hero p { color: rgba(255,255,255,0.85); font-size: 18px; margin-bottom: 32px; }
  .hero-btns { display: flex; gap: 16px; flex-wrap: wrap; }
  .btn-primary { background: #F97316; color: white; padding: 16px 32px; border-radius: 30px; text-decoration: none; font-weight: bold; font-size: 16px; transition: all 0.3s; box-shadow: 0 4px 20px rgba(249,115,22,0.4); }
  .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 8px 30px rgba(249,115,22,0.5); }
  .btn-secondary { background: transparent; color: white; padding: 16px 32px; border-radius: 30px; text-decoration: none; font-weight: bold; font-size: 16px; border: 2px solid rgba(255,255,255,0.5); transition: all 0.3s; }
  .btn-secondary:hover { border-color: white; background: rgba(255,255,255,0.1); }
  .hero-visual { background: rgba(255,255,255,0.08); border-radius: 16px; padding: 30px; border: 1px solid rgba(255,255,255,0.1); }
  .hero-stat { text-align: center; padding: 16px; }
  .hero-stat .num { font-size: 40px; font-weight: bold; color: #14B8A6; }
  .hero-stat .label { color: rgba(255,255,255,0.7); font-size: 13px; }
  .stats-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1px; background: rgba(255,255,255,0.1); border-radius: 12px; overflow: hidden; }

  /* HOW IT WORKS */
  .section { padding: 90px 40px; }
  .section-inner { max-width: 1200px; margin: 0 auto; }
  .section-title { text-align: center; font-size: 36px; font-weight: bold; color: #003366; margin-bottom: 12px; }
  .section-subtitle { text-align: center; color: #666; font-size: 17px; max-width: 600px; margin: 0 auto 60px; }
  .steps-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 32px; }
  .step-card { text-align: center; padding: 32px 20px; background: white; border-radius: 16px; box-shadow: 0 4px 20px rgba(0,0,0,0.06); position: relative; border-top: 4px solid #14B8A6; }
  .step-num { width: 50px; height: 50px; background: linear-gradient(135deg, #003366, #14B8A6); border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-size: 20px; font-weight: bold; margin: 0 auto 16px; }
  .step-icon { font-size: 36px; margin-bottom: 12px; }
  .step-card h3 { color: #003366; font-size: 17px; margin-bottom: 10px; }
  .step-card p { color: #666; font-size: 14px; line-height: 1.7; }

  /* FEATURES */
  .features-section { background: #f8fffe; }
  .features-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }
  .feature-card { background: white; border-radius: 12px; padding: 28px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); border-left: 4px solid #14B8A6; }
  .feature-card.orange { border-left-color: #F97316; }
  .feature-icon { font-size: 32px; margin-bottom: 12px; }
  .feature-card h3 { color: #003366; font-size: 16px; margin-bottom: 8px; }
  .feature-card p { color: #666; font-size: 14px; }

  /* PRICING */
  .pricing-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 24px; margin-top: 20px; }
  .price-card { background: white; border-radius: 16px; padding: 32px 24px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); text-align: center; position: relative; border: 2px solid transparent; transition: all 0.3s; }
  .price-card:hover { transform: translateY(-4px); box-shadow: 0 12px 40px rgba(0,0,0,0.12); }
  .price-card.popular { border-color: #14B8A6; }
  .popular-badge { position: absolute; top: -12px; left: 50%; transform: translateX(-50%); background: linear-gradient(135deg, #14B8A6, #003366); color: white; padding: 4px 20px; border-radius: 20px; font-size: 12px; font-weight: bold; white-space: nowrap; }
  .price-name { font-size: 18px; font-weight: bold; color: #003366; margin-bottom: 8px; }
  .price-amount { font-size: 40px; font-weight: bold; color: #14B8A6; }
  .price-amount span { font-size: 16px; color: #888; }
  .price-packets { color: #F97316; font-size: 14px; font-weight: bold; margin: 8px 0 20px; }
  .price-features { list-style: none; text-align: left; margin-bottom: 24px; }
  .price-features li { padding: 6px 0; font-size: 13px; color: #555; border-bottom: 1px solid #f5f5f5; }
  .price-features li::before { content: "✅ "; }
  .price-features li.no::before { content: "❌ "; color: #ccc; }
  .price-features li.no { color: #ccc; }
  .btn-plan { display: block; background: linear-gradient(135deg, #003366, #14B8A6); color: white; padding: 14px; border-radius: 10px; text-decoration: none; font-weight: bold; transition: all 0.3s; }
  .btn-plan:hover { opacity: 0.9; transform: translateY(-1px); }
  .btn-plan.orange { background: linear-gradient(135deg, #F97316, #003366); }

  /* FAQ */
  .faq-list { max-width: 800px; margin: 0 auto; }
  .faq-item { background: white; border-radius: 10px; margin-bottom: 12px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
  .faq-q { padding: 20px 24px; font-weight: bold; color: #003366; cursor: pointer; display: flex; justify-content: space-between; align-items: center; }
  .faq-a { padding: 0 24px 20px; color: #666; font-size: 14px; line-height: 1.8; display: none; }
  .faq-item.open .faq-a { display: block; }
  .faq-item.open .faq-arrow { transform: rotate(180deg); }
  .faq-arrow { transition: transform 0.3s; }

  /* TESTIMONIALS */
  .testimonials-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 24px; }
  .testimonial-card { background: white; border-radius: 12px; padding: 28px; box-shadow: 0 4px 16px rgba(0,0,0,0.07); }
  .stars { color: #F97316; font-size: 18px; margin-bottom: 12px; }
  .testimonial-text { color: #555; font-size: 14px; font-style: italic; margin-bottom: 16px; line-height: 1.7; }
  .testimonial-author { color: #003366; font-weight: bold; font-size: 14px; }
  .testimonial-role { color: #888; font-size: 12px; }

  /* CTA */
  .cta-section { background: linear-gradient(135deg, #003366, #14B8A6); padding: 90px 40px; text-align: center; }
  .cta-section h2 { color: white; font-size: 40px; margin-bottom: 16px; }
  .cta-section p { color: rgba(255,255,255,0.85); font-size: 18px; margin-bottom: 36px; }

  /* FOOTER */
  footer { background: #1a1a2e; color: rgba(255,255,255,0.6); padding: 40px; text-align: center; font-size: 13px; }
  footer a { color: #14B8A6; text-decoration: none; }

  @media (max-width: 768px) {
    .hero-content { grid-template-columns: 1fr; }
    .steps-grid, .features-grid, .pricing-grid, .testimonials-grid { grid-template-columns: 1fr; }
    .hero h1 { font-size: 32px; }
    nav { padding: 0 20px; }
    .nav-links { display: none; }
  }
</style>
</head>
<body>

<!-- NAVIGATION -->
<nav>
  <div class="nav-logo">Job<span>Concierge</span></div>
  <div class="nav-links">
    <a href="#how-it-works">Comment ça marche</a>
    <a href="#features">Fonctionnalités</a>
    <a href="#pricing">Tarifs</a>
    <a href="#faq">FAQ</a>
    <a href="http://localhost:5001" class="nav-cta">Commencer gratuitement →</a>
  </div>
</nav>

<!-- HERO -->
<section class="hero" id="home">
  <div class="hero-content">
    <div>
      <div class="hero-badge">🚀 IA + Automatisation = Votre avantage</div>
      <h1>Postulez plus vite, décrochez le job <span>parfait</span></h1>
      <p>Transférez une offre d'emploi par email et recevez automatiquement un dossier de candidature professionnel — CV, lettre de motivation, guide d'entrevue et plus encore.</p>
      <div class="hero-btns">
        <a href="http://localhost:5001" class="btn-primary">Essai gratuit 7 jours →</a>
        <a href="#how-it-works" class="btn-secondary">Comment ça marche</a>
      </div>
    </div>
    <div class="hero-visual">
      <div class="stats-grid">
        <div class="hero-stat"><div class="num">5</div><div class="label">Documents par candidature</div></div>
        <div class="hero-stat"><div class="num">19h</div><div class="label">Envoi quotidien</div></div>
        <div class="hero-stat"><div class="num">IA</div><div class="label">GPT-4 Powered</div></div>
        <div class="hero-stat"><div class="num">ATS</div><div class="label">Optimisé</div></div>
        <div class="hero-stat"><div class="num">7j</div><div class="label">Essai gratuit</div></div>
        <div class="hero-stat"><div class="num">24/7</div><div class="label">Automatique</div></div>
      </div>
    </div>
  </div>
</section>

<!-- HOW IT WORKS -->
<section class="section" id="how-it-works">
  <div class="section-inner">
    <div class="section-title">Comment ça fonctionne</div>
    <div class="section-subtitle">4 étapes simples pour automatiser votre recherche d'emploi</div>
    <div class="steps-grid">
      <div class="step-card">
        <div class="step-icon">📝</div>
        <div class="step-num">1</div>
        <h3>Inscrivez-vous</h3>
        <p>Créez votre compte en 2 minutes avec notre chatbot Ramses et téléchargez votre CV master.</p>
      </div>
      <div class="step-card">
        <div class="step-icon">📧</div>
        <div class="step-num">2</div>
        <h3>Transférez les offres</h3>
        <p>Configurez le transfert automatique. Dès que vous voyez une offre intéressante, transférez-la!</p>
      </div>
      <div class="step-card">
        <div class="step-icon">🤖</div>
        <div class="step-num">3</div>
        <h3>L'IA travaille pour vous</h3>
        <p>GPT-4 analyse l'offre, adapte votre CV, génère la lettre, prépare les questions d'entrevue.</p>
      </div>
      <div class="step-card">
        <div class="step-icon">🎯</div>
        <div class="step-num">4</div>
        <h3>Recevez vos dossiers</h3>
        <p>À 19h chaque jour, recevez tous vos dossiers de candidature personnalisés prêts à l'envoi!</p>
      </div>
    </div>
  </div>
</section>

<!-- FEATURES -->
<section class="section features-section" id="features">
  <div class="section-inner">
    <div class="section-title">Ce que vous recevez</div>
    <div class="section-subtitle">Chaque dossier de candidature contient jusqu'à 5 documents professionnels</div>
    <div class="features-grid">
      <div class="feature-card">
        <div class="feature-icon">📄</div>
        <h3>CV Personnalisé (.docx)</h3>
        <p>Adapté aux mots-clés de l'offre, optimisé ATS, avec résumé professionnel et bullets percutants.</p>
      </div>
      <div class="feature-card orange">
        <div class="feature-icon">✉️</div>
        <h3>Lettre de Motivation (.docx)</h3>
        <p>3-4 paragraphes personnalisés selon l'entreprise et le poste. Ton professionnel et engageant.</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon">🎤</div>
        <h3>Guide d'Entrevue (.docx)</h3>
        <p>Questions comportementales + techniques avec réponses suggérées basées sur votre expérience.</p>
      </div>
      <div class="feature-card orange">
        <div class="feature-icon">💼</div>
        <h3>Message LinkedIn (.docx)</h3>
        <p>Message personnalisé pour contacter le recruteur et sortir du lot sur LinkedIn.</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon">🙏</div>
        <h3>Note de Remerciement (.docx)</h3>
        <p>À envoyer après l'entrevue pour faire bonne impression et maintenir le contact.</p>
      </div>
      <div class="feature-card orange">
        <div class="feature-icon">📊</div>
        <h3>Tracker Excel (.xlsx)</h3>
        <p>Suivi cumulatif de toutes vos candidatures avec dashboard, dropdowns et formules automatiques.</p>
      </div>
    </div>
  </div>
</section>

<!-- PRICING -->
<section class="section" id="pricing">
  <div class="section-inner">
    <div class="section-title">Choisissez votre plan</div>
    <div class="section-subtitle">Commencez avec 7 jours d'essai gratuit — aucune carte de crédit requise</div>
    <div class="pricing-grid">
      <div class="price-card">
        <div class="price-name">Basic</div>
        <div class="price-amount">149$<span>/mois</span></div>
        <div class="price-packets">5 dossiers/jour</div>
        <ul class="price-features">
          <li>CV personnalisé</li>
          <li>Lettre de motivation</li>
          <li class="no">Messages LinkedIn</li>
          <li class="no">Guide d'entrevue</li>
          <li class="no">Note de remerciement</li>
          <li class="no">Résumé hebdomadaire</li>
        </ul>
        <a href="http://localhost:5001" class="btn-plan">Commencer</a>
      </div>
      <div class="price-card">
        <div class="price-name">Pro</div>
        <div class="price-amount">249$<span>/mois</span></div>
        <div class="price-packets">10 dossiers/jour</div>
        <ul class="price-features">
          <li>CV personnalisé</li>
          <li>Lettre de motivation</li>
          <li>Messages LinkedIn</li>
          <li class="no">Guide d'entrevue</li>
          <li class="no">Note de remerciement</li>
          <li>Résumé hebdomadaire</li>
        </ul>
        <a href="http://localhost:5001" class="btn-plan">Commencer</a>
      </div>
      <div class="price-card popular">
        <div class="popular-badge">⭐ PLUS POPULAIRE</div>
        <div class="price-name">Elite</div>
        <div class="price-amount">399$<span>/mois</span></div>
        <div class="price-packets">15 dossiers/jour</div>
        <ul class="price-features">
          <li>CV personnalisé</li>
          <li>Lettre de motivation</li>
          <li>Messages LinkedIn</li>
          <li>Guide d'entrevue complet</li>
          <li>Note de remerciement</li>
          <li>Résumé hebdomadaire</li>
        </ul>
        <a href="http://localhost:5001" class="btn-plan orange">Commencer →</a>
      </div>
      <div class="price-card">
        <div class="price-name">VIP</div>
        <div class="price-amount">599$<span>/mois</span></div>
        <div class="price-packets">20 dossiers/jour</div>
        <ul class="price-features">
          <li>Tout du plan Elite</li>
          <li>Support même jour</li>
          <li>CV illimités/mois</li>
          <li>Priorité traitement</li>
        </ul>
        <a href="http://localhost:5001" class="btn-plan">Commencer</a>
      </div>
    </div>
    <p style="text-align:center;color:#888;margin-top:24px;font-size:13px;">
      🆓 Essai gratuit: 7 jours, 3 dossiers/jour — Aucune carte de crédit requise
    </p>
  </div>
</section>

<!-- TESTIMONIALS -->
<section class="section" style="background:#f8fffe;" id="testimonials">
  <div class="section-inner">
    <div class="section-title">Ce que disent nos utilisateurs</div>
    <div class="testimonials-grid">
      <div class="testimonial-card">
        <div class="stars">★★★★★</div>
        <div class="testimonial-text">"J'ai décroché 3 entrevues en 2 semaines grâce à Job Concierge. Les CV personnalisés font vraiment la différence!"</div>
        <div class="testimonial-author">Marie L.</div>
        <div class="testimonial-role">Gestionnaire de projet — Montréal</div>
      </div>
      <div class="testimonial-card">
        <div class="stars">★★★★★</div>
        <div class="testimonial-text">"Le guide d'entrevue est incroyable. Les questions sont exactement ce qu'on m'a posé. Je me suis senti tellement préparé!"</div>
        <div class="testimonial-author">Kevin T.</div>
        <div class="testimonial-role">Développeur Web — Toronto</div>
      </div>
      <div class="testimonial-card">
        <div class="stars">★★★★★</div>
        <div class="testimonial-text">"Je postuле à 5 postes par jour sans effort. Le tracker Excel est super pratique pour ne rien oublier."</div>
        <div class="testimonial-author">Sophie M.</div>
        <div class="testimonial-role">Comptable — Québec</div>
      </div>
    </div>
  </div>
</section>

<!-- FAQ -->
<section class="section" id="faq">
  <div class="section-inner">
    <div class="section-title">Questions fréquentes</div>
    <div class="faq-list">
      <div class="faq-item">
        <div class="faq-q" onclick="toggleFaq(this)">Comment configurer le transfert d'emails? <span class="faq-arrow">▼</span></div>
        <div class="faq-a">Dans Gmail: Paramètres → Filtres → Créer un filtre → Transférer vers mielconsulting55@gmail.com. Dans Outlook: Règles → Transférer les messages. Assurez-vous que votre email d'expéditeur correspond à celui enregistré.</div>
      </div>
      <div class="faq-item">
        <div class="faq-q" onclick="toggleFaq(this)">À quelle heure reçois-je mes dossiers? <span class="faq-arrow">▼</span></div>
        <div class="faq-a">Les dossiers sont envoyés chaque soir à 19h. Les offres reçues après 18h sont traitées le lendemain. Un résumé hebdomadaire est envoyé le samedi (plans Pro et plus).</div>
      </div>
      <div class="faq-item">
        <div class="faq-q" onclick="toggleFaq(this)">L'IA peut-elle vraiment personnaliser mon CV? <span class="faq-arrow">▼</span></div>
        <div class="faq-a">Oui! Nous utilisons GPT-4 pour analyser chaque offre d'emploi et adapter votre CV en conséquence: résumé professionnel ciblé, bullets d'expérience optimisés avec les mots-clés de l'offre, et compétences mises en valeur selon le poste.</div>
      </div>
      <div class="faq-item">
        <div class="faq-q" onclick="toggleFaq(this)">Comment fournir mon CV? <span class="faq-arrow">▼</span></div>
        <div class="faq-a">Lors de l'inscription avec Ramses, vous pouvez coller le texte de votre CV directement dans le chat. Vous pouvez aussi le mettre à jour en contactant notre support.</div>
      </div>
      <div class="faq-item">
        <div class="faq-q" onclick="toggleFaq(this)">Puis-je changer de plan? <span class="faq-arrow">▼</span></div>
        <div class="faq-a">Oui, vous pouvez upgrader ou downgrader votre plan à tout moment. Contactez-nous par email à mielconsulting55@gmail.com.</div>
      </div>
      <div class="faq-item">
        <div class="faq-q" onclick="toggleFaq(this)">En quelle langue sont les documents? <span class="faq-arrow">▼</span></div>
        <div class="faq-a">Les documents sont générés dans la langue de l'offre d'emploi (français ou anglais). Si l'offre est bilingue, nous privilégions le français pour le marché québécois.</div>
      </div>
    </div>
  </div>
</section>

<!-- CTA FINAL -->
<section class="cta-section">
  <h2>Prêt à automatiser votre recherche d'emploi?</h2>
  <p>Rejoignez des centaines de candidats qui utilisent déjà Job Concierge pour décrocher leur emploi de rêve.</p>
  <a href="http://localhost:5001" class="btn-primary" style="display:inline-block;font-size:18px;padding:18px 40px;">Commencer gratuitement — 7 jours d'essai →</a>
</section>

<!-- FOOTER -->
<footer>
  <p style="font-size:18px;font-weight:bold;color:white;margin-bottom:12px;">Job<span style="color:#14B8A6;">Concierge</span></p>
  <p>Automatisez votre recherche d'emploi avec l'intelligence artificielle</p>
  <p style="margin-top:16px;">
    <a href="mailto:mielconsulting55@gmail.com">mielconsulting55@gmail.com</a> |
    <a href="http://localhost:5001">Inscription</a> |
    <a href="http://localhost:5000">Admin</a>
  </p>
  <p style="margin-top:20px;font-size:11px;">© 2024 Job Concierge. Tous droits réservés.</p>
</footer>

<script>
function toggleFaq(el) {
  const item = el.parentElement;
  item.classList.toggle('open');
}
</script>
</body>
</html>"""


@app.route("/")
def home():
    return render_template_string(WEBSITE_TEMPLATE)


@app.route("/inscription")
def inscription():
    return redirect("http://localhost:5001")


if __name__ == "__main__":
    print("🌐 Site marketing: http://localhost:5002")
    app.run(debug=True, port=5002)
