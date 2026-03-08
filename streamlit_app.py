# -*- coding: utf-8 -*-
import streamlit as st
import sys
import os
import time
import random
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mode démo sécurisé pour Streamlit Cloud (pas besoin des clés API)
DEMO_MODE = True
try:
    from config.settings import BASE_DIR
    from app.user_manager import get_stats, get_all_users
    DEMO_MODE = False
except Exception:
    DEMO_MODE = True

# ─────────────────────────────────────────────────────────────────────────────
# CONFIG PAGE
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Job Concierge — Automatisez vos candidatures",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────────
# CSS GLOBAL
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Fonts & Reset */
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', Arial, sans-serif; }

  /* Hide Streamlit defaults */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding: 0 !important; max-width: 100% !important; }

  /* ── HERO ── */
  .hero {
    background: linear-gradient(135deg, #003366 0%, #0a4a8c 45%, #14B8A6 100%);
    padding: 70px 60px 80px;
    text-align: center;
    position: relative;
    overflow: hidden;
  }
  .hero::before {
    content: "";
    position: absolute; top: -50%; left: -50%;
    width: 200%; height: 200%;
    background: radial-gradient(circle at 70% 30%, rgba(20,184,166,0.15) 0%, transparent 50%);
  }
  .hero-badge {
    display: inline-block;
    background: rgba(249,115,22,0.2);
    border: 1px solid #F97316;
    color: #F97316;
    padding: 6px 20px;
    border-radius: 25px;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 22px;
    letter-spacing: 1px;
  }
  .hero h1 {
    color: white;
    font-size: 52px;
    font-weight: 800;
    line-height: 1.15;
    margin: 0 0 18px;
  }
  .hero h1 span { color: #14B8A6; }
  .hero p {
    color: rgba(255,255,255,0.82);
    font-size: 19px;
    max-width: 680px;
    margin: 0 auto 36px;
    line-height: 1.7;
  }
  .hero-stats {
    display: flex;
    justify-content: center;
    gap: 50px;
    margin-top: 48px;
    flex-wrap: wrap;
  }
  .hero-stat { text-align: center; }
  .hero-stat .num {
    font-size: 42px;
    font-weight: 800;
    color: #14B8A6;
    display: block;
  }
  .hero-stat .lbl {
    color: rgba(255,255,255,0.7);
    font-size: 13px;
    margin-top: 4px;
  }

  /* ── SECTIONS ── */
  .section { padding: 70px 60px; }
  .section.gray { background: #f8fffe; }
  .section.dark { background: #003366; }
  .section-title {
    font-size: 36px;
    font-weight: 800;
    color: #003366;
    text-align: center;
    margin-bottom: 10px;
  }
  .section-title.white { color: white; }
  .section-sub {
    text-align: center;
    color: #666;
    font-size: 17px;
    max-width: 600px;
    margin: 0 auto 50px;
  }
  .section-sub.white { color: rgba(255,255,255,0.8); }

  /* ── CARDS COMMENT ÇA MARCHE ── */
  .steps-row { display: flex; gap: 24px; justify-content: center; flex-wrap: wrap; }
  .step-card {
    background: white;
    border-radius: 16px;
    padding: 32px 24px;
    text-align: center;
    flex: 1;
    min-width: 200px;
    max-width: 240px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.07);
    border-top: 4px solid #14B8A6;
    position: relative;
  }
  .step-card.orange { border-top-color: #F97316; }
  .step-num {
    width: 44px; height: 44px;
    background: linear-gradient(135deg, #003366, #14B8A6);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    color: white; font-size: 18px; font-weight: bold;
    margin: 0 auto 14px;
  }
  .step-icon { font-size: 38px; margin-bottom: 12px; }
  .step-card h3 { color: #003366; font-size: 16px; margin-bottom: 10px; font-weight: 700; }
  .step-card p { color: #666; font-size: 13px; line-height: 1.7; }

  /* ── FEATURES ── */
  .features-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    max-width: 1100px;
    margin: 0 auto;
  }
  .feat-card {
    background: white;
    border-radius: 14px;
    padding: 26px;
    box-shadow: 0 3px 14px rgba(0,0,0,0.06);
    border-left: 4px solid #14B8A6;
  }
  .feat-card.orange { border-left-color: #F97316; }
  .feat-icon { font-size: 34px; margin-bottom: 10px; }
  .feat-card h3 { color: #003366; font-size: 15px; margin-bottom: 7px; font-weight: 700; }
  .feat-card p { color: #666; font-size: 13px; line-height: 1.6; }

  /* ── PRICING ── */
  .pricing-grid {
    display: flex;
    gap: 20px;
    justify-content: center;
    flex-wrap: wrap;
    max-width: 1100px;
    margin: 0 auto;
  }
  .price-card {
    background: white;
    border-radius: 16px;
    padding: 32px 24px;
    flex: 1; min-width: 220px; max-width: 255px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    text-align: center;
    position: relative;
    border: 2px solid transparent;
    transition: transform 0.2s;
  }
  .price-card:hover { transform: translateY(-4px); }
  .price-card.popular {
    border-color: #14B8A6;
    box-shadow: 0 8px 40px rgba(20,184,166,0.2);
  }
  .popular-tag {
    position: absolute; top: -13px; left: 50%; transform: translateX(-50%);
    background: linear-gradient(135deg, #14B8A6, #003366);
    color: white; padding: 4px 18px; border-radius: 20px;
    font-size: 11px; font-weight: 700; white-space: nowrap;
  }
  .price-name { font-size: 17px; font-weight: 700; color: #003366; margin-bottom: 6px; }
  .price-amount { font-size: 38px; font-weight: 800; color: #14B8A6; }
  .price-amount .mo { font-size: 15px; color: #999; font-weight: 400; }
  .price-pkts { color: #F97316; font-size: 13px; font-weight: 600; margin: 6px 0 18px; }
  .price-feats { list-style: none; padding: 0; text-align: left; margin-bottom: 22px; }
  .price-feats li { font-size: 12px; color: #555; padding: 5px 0; border-bottom: 1px solid #f5f5f5; }
  .price-feats li.yes::before { content: "✅ "; }
  .price-feats li.no { color: #ccc; }
  .price-feats li.no::before { content: "❌ "; }
  .btn-plan {
    display: block; width: 100%;
    background: linear-gradient(135deg, #003366, #14B8A6);
    color: white; border: none; border-radius: 10px;
    padding: 12px; font-weight: 700; font-size: 14px;
    cursor: pointer; text-decoration: none;
  }
  .btn-plan.orange { background: linear-gradient(135deg, #F97316, #003366); }

  /* ── TESTIMONIALS ── */
  .testi-grid {
    display: grid; grid-template-columns: repeat(3,1fr);
    gap: 22px; max-width: 1000px; margin: 0 auto;
  }
  .testi-card {
    background: rgba(255,255,255,0.08);
    border-radius: 14px; padding: 26px;
    border: 1px solid rgba(255,255,255,0.12);
  }
  .stars { color: #F97316; font-size: 16px; margin-bottom: 12px; }
  .testi-text { color: rgba(255,255,255,0.85); font-size: 14px; font-style: italic; line-height: 1.7; margin-bottom: 14px; }
  .testi-author { color: #14B8A6; font-weight: 700; font-size: 14px; }
  .testi-role { color: rgba(255,255,255,0.5); font-size: 12px; }

  /* ── CTA ── */
  .cta-box {
    background: linear-gradient(135deg, #003366, #14B8A6);
    border-radius: 20px; padding: 60px 40px; text-align: center;
    margin: 0 60px 60px;
  }
  .cta-box h2 { color: white; font-size: 36px; font-weight: 800; margin-bottom: 14px; }
  .cta-box p { color: rgba(255,255,255,0.85); font-size: 17px; margin-bottom: 30px; }

  /* ── FOOTER ── */
  .footer {
    background: #0a0a1a; color: rgba(255,255,255,0.5);
    padding: 40px 60px; text-align: center; font-size: 13px;
  }
  .footer a { color: #14B8A6; text-decoration: none; }

  /* ── DEMO BOX ── */
  .demo-box {
    background: #1e2a3a;
    border-radius: 12px; padding: 24px;
    font-family: monospace; font-size: 13px; color: #a0f0a0;
    border: 1px solid #14B8A6;
    max-width: 600px; margin: 0 auto;
  }
  .demo-line { margin: 4px 0; }
  .demo-line.gray { color: #888; }
  .demo-line.teal { color: #14B8A6; }
  .demo-line.orange { color: #F97316; }

  /* ── STAT BADGE ── */
  .stat-badge {
    display: inline-flex; align-items: center; gap: 8px;
    background: rgba(20,184,166,0.12);
    border: 1px solid rgba(20,184,166,0.3);
    border-radius: 8px; padding: 8px 16px;
    margin: 6px;
  }
  .stat-badge .val { font-size: 22px; font-weight: 800; color: #14B8A6; }
  .stat-badge .lbl { font-size: 12px; color: #666; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR NAVIGATION
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:20px 0;">
        <div style="font-size:26px;font-weight:800;color:#003366;">Job<span style="color:#14B8A6;">Concierge</span></div>
        <div style="font-size:12px;color:#888;margin-top:4px;">Votre assistant emploi IA</div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🏠 Accueil", "⚙️ Démo Live", "📊 Dashboard", "💬 Chatbot", "💰 Tarifs"],
        label_visibility="collapsed"
    )
    st.markdown("---")
    st.markdown("""
    <div style="font-size:12px;color:#888;padding:10px;">
        <b style="color:#14B8A6;">Contacts:</b><br>
        mielconsulting55@gmail.com<br><br>
        <b style="color:#14B8A6;">Version:</b> 1.0.0<br>
        <b style="color:#14B8A6;">Statut:</b> 🟢 En ligne
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: ACCUEIL
# ─────────────────────────────────────────────────────────────────────────────
if page == "🏠 Accueil":

    # HERO
    st.markdown("""
    <div class="hero">
        <div class="hero-badge">🚀 POWERED BY GPT-4 — AUTOMATISATION COMPLÈTE</div>
        <h1>Postulez plus vite,<br>décrochez le job <span>parfait</span></h1>
        <p>Transférez une offre d'emploi par email et recevez automatiquement<br>
        un dossier de candidature complet — CV, lettre, guide d'entrevue et plus.</p>
        <div class="hero-stats">
            <div class="hero-stat"><span class="num">5</span><span class="lbl">Documents par candidature</span></div>
            <div class="hero-stat"><span class="num">19h</span><span class="lbl">Envoi quotidien</span></div>
            <div class="hero-stat"><span class="num">GPT-4</span><span class="lbl">Intelligence artificielle</span></div>
            <div class="hero-stat"><span class="num">7j</span><span class="lbl">Essai gratuit</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:30px'></div>", unsafe_allow_html=True)

    # COMMENT ÇA MARCHE
    st.markdown("""
    <div class="section">
        <div class="section-title">Comment ça fonctionne</div>
        <div class="section-sub">4 étapes simples pour automatiser vos candidatures</div>
        <div class="steps-row">
            <div class="step-card">
                <div class="step-icon">📝</div>
                <div class="step-num">1</div>
                <h3>Inscrivez-vous</h3>
                <p>Créez votre compte en 2 minutes via notre chatbot Ramses et partagez votre CV master.</p>
            </div>
            <div class="step-card orange">
                <div class="step-icon">📧</div>
                <div class="step-num">2</div>
                <h3>Transférez l'offre</h3>
                <p>Trouvez une offre intéressante? Transférez-la simplement à notre adresse email.</p>
            </div>
            <div class="step-card">
                <div class="step-icon">🤖</div>
                <div class="step-num">3</div>
                <h3>L'IA travaille</h3>
                <p>GPT-4 analyse l'offre, adapte votre CV et génère tous les documents personnalisés.</p>
            </div>
            <div class="step-card orange">
                <div class="step-icon">🎯</div>
                <div class="step-num">4</div>
                <h3>Recevez vos dossiers</h3>
                <p>À 19h chaque jour, recevez un ZIP complet avec tous vos dossiers prêts à l'envoi!</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # FEATURES
    st.markdown("""
    <div class="section gray">
        <div class="section-title">Ce que vous recevez</div>
        <div class="section-sub">Chaque dossier contient jusqu'à 5 documents professionnels</div>
        <div class="features-grid">
            <div class="feat-card">
                <div class="feat-icon">📄</div>
                <h3>CV Personnalisé (.docx)</h3>
                <p>Adapté aux mots-clés de l'offre, optimisé pour les filtres ATS, avec résumé professionnel percutant.</p>
            </div>
            <div class="feat-card orange">
                <div class="feat-icon">✉️</div>
                <h3>Lettre de Motivation (.docx)</h3>
                <p>3-4 paragraphes personnalisés selon l'entreprise et le poste. Ton professionnel et engageant.</p>
            </div>
            <div class="feat-card">
                <div class="feat-icon">🎤</div>
                <h3>Guide d'Entrevue (.docx)</h3>
                <p>Questions comportementales + techniques avec réponses suggérées basées sur votre expérience réelle.</p>
            </div>
            <div class="feat-card orange">
                <div class="feat-icon">💼</div>
                <h3>Message LinkedIn (.docx)</h3>
                <p>Message personnalisé pour contacter directement le recruteur et vous démarquer de la masse.</p>
            </div>
            <div class="feat-card">
                <div class="feat-icon">🙏</div>
                <h3>Note de Remerciement (.docx)</h3>
                <p>À envoyer après l'entrevue pour laisser une impression durable et maintenir le contact.</p>
            </div>
            <div class="feat-card orange">
                <div class="feat-icon">📊</div>
                <h3>Tracker Excel (.xlsx)</h3>
                <p>Suivi cumulatif de toutes vos candidatures avec dashboard automatique et dropdowns de statut.</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # TESTIMONIALS
    st.markdown("""
    <div class="section dark">
        <div class="section-title white">Ce que disent nos utilisateurs</div>
        <div class="section-sub white">Des résultats concrets, des candidatures qui sortent du lot</div>
        <div class="testi-grid">
            <div class="testi-card">
                <div class="stars">★★★★★</div>
                <div class="testi-text">"J'ai décroché 3 entrevues en 2 semaines! Les CV personnalisés font vraiment la différence — chaque recruteur m'a dit que mon dossier était exceptionnel."</div>
                <div class="testi-author">Marie L.</div>
                <div class="testi-role">Gestionnaire de projet — Montréal</div>
            </div>
            <div class="testi-card">
                <div class="stars">★★★★★</div>
                <div class="testi-text">"Le guide d'entrevue est incroyable. Les questions générées étaient exactement ce qu'on m'a posé. Je me suis senti tellement préparé et confiant!"</div>
                <div class="testi-author">Kevin T.</div>
                <div class="testi-role">Développeur Web — Toronto</div>
            </div>
            <div class="testi-card">
                <div class="stars">★★★★★</div>
                <div class="testi-text">"Je postule à 5 postes par jour sans effort. Le tracker Excel me permet de ne rien oublier. J'ai trouvé un emploi en 3 semaines d'utilisation!"</div>
                <div class="testi-author">Sophie M.</div>
                <div class="testi-role">Comptable — Québec</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # CTA
    st.markdown("""
    <div style="padding:60px 60px 0;">
        <div class="cta-box">
            <h2>Prêt à automatiser votre recherche?</h2>
            <p>Commencez avec 7 jours d'essai gratuit — aucune carte de crédit requise.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # FOOTER
    st.markdown("""
    <div class="footer">
        <div style="font-size:22px;font-weight:800;color:white;margin-bottom:12px;">
            Job<span style="color:#14B8A6;">Concierge</span>
        </div>
        <p>Automatisez votre recherche d'emploi avec l'intelligence artificielle</p>
        <p style="margin-top:14px;">
            <a href="mailto:mielconsulting55@gmail.com">mielconsulting55@gmail.com</a>
        </p>
        <p style="margin-top:18px;font-size:11px;">© 2024 Job Concierge — Tous droits réservés</p>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: DÉMO LIVE
# ─────────────────────────────────────────────────────────────────────────────
elif page == "⚙️ Démo Live":
    st.markdown("""
    <div style="background:linear-gradient(135deg,#003366,#14B8A6);padding:40px 50px;">
        <h1 style="color:white;font-size:36px;font-weight:800;margin:0;">⚙️ Démo Interactive</h1>
        <p style="color:rgba(255,255,255,0.8);margin:8px 0 0;font-size:16px;">
            Simulez la génération d'un dossier de candidature complet
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("### 📧 Étape 1 — Offre d'emploi")
        st.markdown("*Collez ou remplissez les informations de l'offre*")

        company = st.text_input("🏢 Nom de l'entreprise", placeholder="Ex: Desjardins, CGI, BNC...")
        job_title = st.text_input("💼 Titre du poste", placeholder="Ex: Développeur Full Stack...")
        location = st.text_input("📍 Lieu", placeholder="Ex: Montréal, QC")

        job_desc = st.text_area(
            "📋 Description de l'offre",
            placeholder="""Collez ici le contenu de l'offre d'emploi...

Exemple:
Nous recherchons un développeur Full Stack passionné pour rejoindre notre équipe.
- 3+ ans d'expérience en Python, React
- Connaissance des bases de données SQL
- Expérience Agile/Scrum
- Bilinguisme français/anglais requis""",
            height=200
        )

        plan_demo = st.selectbox(
            "📦 Plan simulé",
            ["trial — Essai gratuit", "basic — $149/mois", "pro — $249/mois", "elite — $399/mois", "vip — $599/mois"]
        )

        st.markdown("### 👤 Étape 2 — Profil candidat")
        candidate_name = st.text_input("Votre nom", placeholder="Marie Dupont")
        candidate_exp = st.text_area(
            "Résumé de votre expérience",
            placeholder="Ex: 5 ans d'expérience en développement web, Python, Django, React...",
            height=80
        )

        generate_btn = st.button(
            "🚀 GÉNÉRER LE DOSSIER",
            use_container_width=True,
            type="primary"
        )

    with col2:
        st.markdown("### 📁 Résultat — Dossier généré")

        if generate_btn and company and job_title:
            plan_key = plan_demo.split(" — ")[0]
            plan_features = {
                "trial":  {"docs": 2, "names": ["CV Personnalisé", "Lettre de motivation"]},
                "basic":  {"docs": 2, "names": ["CV Personnalisé", "Lettre de motivation"]},
                "pro":    {"docs": 3, "names": ["CV Personnalisé", "Lettre de motivation", "Message LinkedIn"]},
                "elite":  {"docs": 5, "names": ["CV Personnalisé", "Lettre de motivation", "Message LinkedIn", "Guide d'entrevue", "Note de remerciement"]},
                "vip":    {"docs": 5, "names": ["CV Personnalisé", "Lettre de motivation", "Message LinkedIn", "Guide d'entrevue", "Note de remerciement"]},
            }

            # Animation de génération
            progress_bar = st.progress(0)
            status = st.empty()

            steps = [
                (15, "🔍 Analyse de l'offre d'emploi..."),
                (30, "🧠 Extraction des mots-clés ATS..."),
                (50, "✍️ Génération du CV personnalisé..."),
                (65, "📝 Rédaction de la lettre de motivation..."),
                (80, "🎤 Création du guide d'entrevue..."),
                (95, "📊 Mise à jour du tracker Excel..."),
                (100, "✅ Dossier complet généré!"),
            ]

            for pct, msg in steps:
                progress_bar.progress(pct)
                status.markdown(f"**{msg}**")
                time.sleep(0.4)

            progress_bar.empty()
            status.empty()

            # Résultat
            st.success(f"✅ Dossier généré pour **{job_title}** chez **{company}**!")

            feats = plan_features.get(plan_key, plan_features["basic"])

            st.markdown(f"""
            <div style="background:#f8fffe;border:1px solid #14B8A6;border-radius:12px;padding:24px;margin-top:8px;">
                <div style="font-size:16px;font-weight:800;color:#003366;margin-bottom:16px;">
                    📦 Job_Concierge_{datetime.now().strftime('%Y-%m-%d')}.zip
                </div>
            """, unsafe_allow_html=True)

            doc_icons = {"CV Personnalisé": "📄", "Lettre de motivation": "✉️",
                         "Message LinkedIn": "💼", "Guide d'entrevue": "🎤",
                         "Note de remerciement": "🙏"}

            for doc_name in feats["names"]:
                icon = doc_icons.get(doc_name, "📎")
                safe_company = company.replace(' ', '_')
                safe_title = job_title.replace(' ', '_')
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:10px;padding:10px;background:white;border-radius:8px;margin:6px 0;border:1px solid #e0f2f1;">
                    <span style="font-size:20px;">{icon}</span>
                    <span style="color:#333;font-size:13px;">{doc_name}_{safe_company}_{safe_title}.docx</span>
                    <span style="margin-left:auto;background:#14B8A6;color:white;padding:2px 10px;border-radius:10px;font-size:11px;">✓ Prêt</span>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("""
                <div style="display:flex;align-items:center;gap:10px;padding:10px;background:white;border-radius:8px;margin:6px 0;border:1px solid #e0f2f1;">
                    <span style="font-size:20px;">📊</span>
                    <span style="color:#333;font-size:13px;">Tracker_Candidatures.xlsx</span>
                    <span style="margin-left:auto;background:#14B8A6;color:white;padding:2px 10px;border-radius:10px;font-size:11px;">✓ Mis à jour</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Aperçu simulé du contenu
            st.markdown("---")
            st.markdown("#### 👁️ Aperçu — Résumé professionnel généré")
            candidate = candidate_name or "Le candidat"
            exp_text = candidate_exp or "professionnel expérimenté"
            st.info(f"""
**{candidate}** — {job_title}

{candidate} est un {exp_text}. Fort d'une expertise reconnue dans le domaine, il/elle apporte une vision stratégique et des compétences techniques directement alignées avec les besoins de **{company}**.

Sa capacité à [{job_title.lower()}] fait de lui/elle un atout précieux pour votre équipe, particulièrement dans un contexte {location or "dynamique"} où l'excellence opérationnelle est primordiale.
""")

            st.markdown("#### 📬 Email envoyé à 19h00 :")
            st.markdown(f"""
            <div class="demo-box">
                <div class="demo-line teal">De: Job Concierge &lt;mielconsulting55@gmail.com&gt;</div>
                <div class="demo-line">À: {candidate_name or 'vous'}@email.com</div>
                <div class="demo-line orange">Sujet: 🎯 Job Concierge — 1 dossier prêt pour {datetime.now().strftime('%Y-%m-%d')}</div>
                <div class="demo-line gray">────────────────────────────────────</div>
                <div class="demo-line">📎 Job_Concierge_{datetime.now().strftime('%Y-%m-%d')}.zip (2.4 MB)</div>
                <div class="demo-line gray">Contient {feats['docs']+1} fichiers</div>
            </div>
            """, unsafe_allow_html=True)

        elif generate_btn:
            st.warning("⚠️ Veuillez remplir au minimum le nom de l'entreprise et le titre du poste.")
        else:
            st.markdown("""
            <div style="background:#f8fffe;border:2px dashed #14B8A6;border-radius:12px;padding:60px;text-align:center;margin-top:20px;">
                <div style="font-size:48px;margin-bottom:16px;">🎯</div>
                <div style="font-size:18px;font-weight:700;color:#003366;margin-bottom:8px;">
                    Remplissez le formulaire et cliquez sur<br>"Générer le dossier"
                </div>
                <div style="color:#888;font-size:14px;">
                    Vous verrez la génération en temps réel
                </div>
            </div>
            """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────
elif page == "📊 Dashboard":
    st.markdown("""
    <div style="background:linear-gradient(135deg,#003366,#14B8A6);padding:40px 50px;">
        <h1 style="color:white;font-size:36px;font-weight:800;margin:0;">📊 Dashboard Admin</h1>
        <p style="color:rgba(255,255,255,0.8);margin:8px 0 0;">Vue d'ensemble de la plateforme</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # Essayer de charger les vraies stats
    try:
        from app.user_manager import get_stats, get_all_users
        stats = get_stats()
        users = get_all_users()
        real_data = True
    except Exception:
        stats = {"total_users": 0, "active_users": 0, "trial_users": 0,
                 "paid_users": 0, "total_packets": 0,
                 "plan_distribution": {"trial": 0, "basic": 0, "pro": 0, "elite": 0, "vip": 0}}
        users = []
        real_data = False

    # Si pas de données, utiliser des données démo
    if stats["total_users"] == 0:
        st.info("💡 Mode démo — Données simulées (aucun utilisateur réel encore)")
        stats = {
            "total_users": 47, "active_users": 38, "trial_users": 12,
            "paid_users": 26, "total_packets": 312,
            "plan_distribution": {"trial": 12, "basic": 8, "pro": 11, "elite": 15, "vip": 1}
        }
        users_demo = True
    else:
        users_demo = False

    # KPI CARDS
    col1, col2, col3, col4, col5 = st.columns(5)
    kpis = [
        (col1, "👥 Utilisateurs", stats["total_users"], "#14B8A6"),
        (col2, "✅ Actifs", stats["active_users"], "#22c55e"),
        (col3, "🆓 Essais", stats["trial_users"], "#F97316"),
        (col4, "💳 Payants", stats["paid_users"], "#8b5cf6"),
        (col5, "📁 Dossiers", stats["total_packets"], "#003366"),
    ]
    for col, label, val, color in kpis:
        with col:
            st.markdown(f"""
            <div style="background:white;border-radius:12px;padding:20px;text-align:center;
                        box-shadow:0 2px 12px rgba(0,0,0,0.07);border-top:4px solid {color};">
                <div style="font-size:12px;color:#888;font-weight:600;text-transform:uppercase;letter-spacing:1px;">{label}</div>
                <div style="font-size:36px;font-weight:800;color:{color};margin-top:8px;">{val}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:24px'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1], gap="large")

    with col_left:
        st.markdown("#### 📈 Distribution des plans")
        import streamlit as st2
        plan_data = stats["plan_distribution"]
        plan_colors = {
            "trial": "#fce4ec", "basic": "#e3f2fd",
            "pro": "#f3e5f5", "elite": "#e8f5e9", "vip": "#fff8e1"
        }
        for plan, count in plan_data.items():
            total = sum(plan_data.values()) or 1
            pct = int((count / total) * 100)
            color = {"trial": "#F97316", "basic": "#60a5fa", "pro": "#a78bfa",
                     "elite": "#14B8A6", "vip": "#fbbf24"}.get(plan, "#888")
            st.markdown(f"""
            <div style="margin:10px 0;">
                <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                    <span style="font-size:13px;font-weight:600;color:#333;">{plan.upper()}</span>
                    <span style="font-size:13px;color:#888;">{count} utilisateurs ({pct}%)</span>
                </div>
                <div style="background:#f0f0f0;border-radius:8px;height:10px;overflow:hidden;">
                    <div style="background:{color};width:{pct}%;height:100%;border-radius:8px;transition:width 0.5s;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # MRR
        plan_prices = {"basic": 149, "pro": 249, "elite": 399, "vip": 599}
        mrr = sum(plan_prices.get(p, 0) * c for p, c in plan_data.items())
        st.markdown(f"""
        <div style="background:linear-gradient(135deg,#003366,#14B8A6);border-radius:12px;
                    padding:20px;text-align:center;margin-top:16px;">
            <div style="color:rgba(255,255,255,0.8);font-size:13px;">💰 MRR ESTIMÉ</div>
            <div style="color:white;font-size:36px;font-weight:800;">{mrr:,}$</div>
            <div style="color:rgba(255,255,255,0.6);font-size:12px;">Revenu mensuel récurrent</div>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        st.markdown("#### 📅 Activité récente (7 jours)")

        # Données simulées d'activité
        days = [(datetime.now() - timedelta(days=i)).strftime("%d/%m") for i in range(6, -1, -1)]
        packets_per_day = [random.randint(8, 45) for _ in range(7)]
        emails_per_day = [p + random.randint(2, 10) for p in packets_per_day]

        import pandas as pd
        df = pd.DataFrame({
            "Jour": days,
            "Dossiers générés": packets_per_day,
            "Emails reçus": emails_per_day,
        })
        st.bar_chart(df.set_index("Jour"))

        st.markdown("#### 🕐 Dernières activités")
        activities = [
            ("🟢", "nouvel utilisateur inscrit", "Plan Elite", "il y a 12 min"),
            ("📧", "23 emails traités", "Tous utilisateurs", "il y a 1h"),
            ("📦", "18 dossiers envoyés", "Email 19h00", "il y a 2h"),
            ("🆕", "utilisateur inscrit", "Plan Pro", "il y a 3h"),
            ("📊", "Résumé hebdo envoyé", "6 utilisateurs", "Samedi"),
        ]
        for icon, action, detail, when in activities:
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:12px;padding:10px;background:white;
                        border-radius:8px;margin:6px 0;box-shadow:0 1px 4px rgba(0,0,0,0.05);">
                <span style="font-size:18px;">{icon}</span>
                <div style="flex:1;">
                    <div style="font-size:13px;font-weight:600;color:#333;">{action}</div>
                    <div style="font-size:11px;color:#888;">{detail}</div>
                </div>
                <span style="font-size:11px;color:#aaa;">{when}</span>
            </div>
            """, unsafe_allow_html=True)

    # TABLEAU UTILISATEURS
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.markdown("#### 👥 Utilisateurs")

    if users and not users_demo:
        import pandas as pd
        df_users = pd.DataFrame([{
            "ID": u.get("user_id", ""),
            "Nom": u.get("name", ""),
            "Email": u.get("email", ""),
            "Plan": u.get("plan", "").upper(),
            "Statut": u.get("status", ""),
            "Dossiers": u.get("total_packets", 0),
            "Inscrit": (u.get("created_at") or "")[:10],
        } for u in users])
        st.dataframe(df_users, use_container_width=True, hide_index=True)
    else:
        # Données démo
        import pandas as pd
        demo_users = [
            {"ID": "A1B2C3D4", "Nom": "Marie Lefebvre", "Email": "marie.l@gmail.com", "Plan": "ELITE", "Statut": "active", "Dossiers": 47, "Inscrit": "2024-01-15"},
            {"ID": "E5F6G7H8", "Nom": "Kevin Tremblay", "Email": "kevin.t@outlook.com", "Plan": "PRO", "Statut": "active", "Dossiers": 31, "Inscrit": "2024-01-20"},
            {"ID": "I9J0K1L2", "Nom": "Sophie Martin", "Email": "sophie.m@gmail.com", "Plan": "VIP", "Statut": "active", "Dossiers": 78, "Inscrit": "2024-01-08"},
            {"ID": "M3N4O5P6", "Nom": "Jean Bouchard", "Email": "jean.b@yahoo.ca", "Plan": "BASIC", "Statut": "active", "Dossiers": 12, "Inscrit": "2024-02-01"},
            {"ID": "Q7R8S9T0", "Nom": "Isabelle Roy", "Email": "isa.roy@gmail.com", "Plan": "TRIAL", "Statut": "trial", "Dossiers": 6, "Inscrit": "2024-02-05"},
        ]
        st.dataframe(pd.DataFrame(demo_users), use_container_width=True, hide_index=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: CHATBOT
# ─────────────────────────────────────────────────────────────────────────────
elif page == "💬 Chatbot":
    st.markdown("""
    <div style="background:linear-gradient(135deg,#003366,#14B8A6);padding:40px 50px;">
        <h1 style="color:white;font-size:36px;font-weight:800;margin:0;">💬 Chatbot Ramses</h1>
        <p style="color:rgba(255,255,255,0.8);margin:8px 0 0;">Assistant d'inscription interactif</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("#### 🤖 Conversation avec Ramses")

        # Historique du chat
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = [
                {"role": "bot", "text": "👋 Bonjour! Je suis **Ramses**, votre assistant Job Concierge.\n\nJe vais vous aider à configurer votre compte en quelques minutes.\n\nCommençons! Quel est votre **prénom et nom complet**?"}
            ]
        if "chat_state" not in st.session_state:
            st.session_state.chat_state = "ask_email"
        if "chat_data" not in st.session_state:
            st.session_state.chat_data = {}

        # Afficher l'historique
        chat_container = st.container()
        with chat_container:
            for msg in st.session_state.chat_history:
                if msg["role"] == "bot":
                    with st.chat_message("assistant", avatar="🤖"):
                        st.markdown(msg["text"])
                else:
                    with st.chat_message("user", avatar="👤"):
                        st.markdown(msg["text"])

        # Input
        user_input = st.chat_input("Tapez votre réponse...")

        if user_input:
            # Ajouter message user
            st.session_state.chat_history.append({"role": "user", "text": user_input})

            # Logique de réponse
            state = st.session_state.chat_state
            data = st.session_state.chat_data

            bot_response = ""
            if state == "ask_email":
                data["name"] = user_input
                bot_response = f"Enchanté, **{user_input.split()[0]}**! 😊\n\nQuelle est votre **adresse email**? C'est l'adresse depuis laquelle vous transférerez les offres d'emploi."
                st.session_state.chat_state = "ask_plan"

            elif state == "ask_plan":
                data["email"] = user_input
                bot_response = """Super! Choisissez votre plan:

🆓 **trial** — Essai 7 jours gratuit, 3 dossiers/jour
💙 **basic** — $149/mois, 5 dossiers/jour
💜 **pro** — $249/mois, 10 dossiers/jour + LinkedIn
💚 **elite** — $399/mois, 15 dossiers/jour + Entrevue ⭐
🏆 **vip** — $599/mois, 20 dossiers/jour + Support immédiat

Tapez le nom du plan choisi:"""
                st.session_state.chat_state = "ask_resume"

            elif state == "ask_resume":
                data["plan"] = user_input.lower()
                bot_response = """Excellent choix! 🎯

Maintenant, **partagez votre CV** (collez le texte ici) ou tapez **PASSER** pour le faire plus tard.

Plus votre CV est détaillé, meilleurs seront vos dossiers de candidature!"""
                st.session_state.chat_state = "confirm"

            elif state == "confirm":
                name = data.get("name", "").split()[0]
                email = data.get("email", "")
                plan = data.get("plan", "trial")
                plan_names = {"trial": "Essai Gratuit", "basic": "Basic", "pro": "Pro", "elite": "Elite", "vip": "VIP"}
                plan_name = plan_names.get(plan, plan.upper())

                bot_response = f"""✅ **Parfait! Votre compte est configuré!**

---
📧 **Email:** {email}
📦 **Plan:** {plan_name}
🆔 **ID:** {''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=8))}

---
**Instructions pour commencer:**
1. Configurez le transfert d'emails vers: `mielconsulting55@gmail.com`
2. Transférez vos prochaines offres d'emploi
3. Recevez vos dossiers à **19h** chaque jour! 🎯

Un email de bienvenue vous a été envoyé à {email}. Bonne chance dans votre recherche! 🚀"""
                st.session_state.chat_state = "done"

            else:
                bot_response = "Votre compte est actif! Avez-vous d'autres questions? 😊"

            st.session_state.chat_history.append({"role": "bot", "text": bot_response})
            st.rerun()

        if st.button("🔄 Recommencer la conversation"):
            st.session_state.chat_history = [
                {"role": "bot", "text": "👋 Bonjour! Je suis **Ramses**, votre assistant Job Concierge.\n\nJe vais vous aider à configurer votre compte en quelques minutes.\n\nCommençons! Quel est votre **prénom et nom complet**?"}
            ]
            st.session_state.chat_state = "ask_email"
            st.session_state.chat_data = {}
            st.rerun()

    with col2:
        st.markdown("#### 📋 Fonctionnalités du chatbot")

        features_chatbot = [
            ("✅", "Inscription guidée étape par étape"),
            ("✅", "Validation de l'email en temps réel"),
            ("✅", "Sélection interactive du plan"),
            ("✅", "Upload du CV par copier-coller"),
            ("✅", "Extraction automatique du CV avec GPT-4"),
            ("✅", "Création instantanée du compte"),
            ("✅", "Email de bienvenue automatique"),
            ("✅", "Instructions de configuration email"),
        ]
        for icon, feat in features_chatbot:
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:10px;padding:10px;background:#f8fffe;
                        border-radius:8px;margin:6px 0;border-left:3px solid #14B8A6;">
                <span>{icon}</span>
                <span style="font-size:14px;color:#333;">{feat}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 🌐 Accès Web")
        st.info("Le chatbot est aussi accessible à:\n**http://localhost:5001**\n\nLancez avec: `python app/chatbot.py`")

        st.markdown("#### 📊 Stats chatbot")
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Inscriptions aujourd'hui", "3", "+1")
            st.metric("Taux de complétion", "87%", "+5%")
        with col_b:
            st.metric("Temps moyen inscription", "2m30s", "-15s")
            st.metric("CVs uploadés", "38", "+3")


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: TARIFS
# ─────────────────────────────────────────────────────────────────────────────
elif page == "💰 Tarifs":
    st.markdown("""
    <div style="background:linear-gradient(135deg,#003366,#14B8A6);padding:40px 50px;">
        <h1 style="color:white;font-size:36px;font-weight:800;margin:0;">💰 Plans & Tarifs</h1>
        <p style="color:rgba(255,255,255,0.8);margin:8px 0 0;">Choisissez le plan adapté à votre recherche d'emploi</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:30px'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="pricing-grid" style="padding:0 40px;">
        <div class="price-card">
            <div class="price-name">🆓 Trial</div>
            <div class="price-amount">0$<span class="mo">/7 jours</span></div>
            <div class="price-pkts">3 dossiers / jour</div>
            <ul class="price-feats">
                <li class="yes">CV personnalisé</li>
                <li class="yes">Lettre de motivation</li>
                <li class="no">Messages LinkedIn</li>
                <li class="no">Guide d'entrevue</li>
                <li class="no">Note de remerciement</li>
                <li class="no">Résumé hebdomadaire</li>
                <li class="yes">Support 48h</li>
            </ul>
            <div class="btn-plan">Commencer gratuitement</div>
        </div>
        <div class="price-card">
            <div class="price-name">💙 Basic</div>
            <div class="price-amount">149$<span class="mo">/mois</span></div>
            <div class="price-pkts">5 dossiers / jour</div>
            <ul class="price-feats">
                <li class="yes">CV personnalisé</li>
                <li class="yes">Lettre de motivation</li>
                <li class="no">Messages LinkedIn</li>
                <li class="no">Guide d'entrevue</li>
                <li class="no">Note de remerciement</li>
                <li class="no">Résumé hebdomadaire</li>
                <li class="yes">Support 48h</li>
                <li class="yes">1 MAJ CV / mois</li>
            </ul>
            <div class="btn-plan">Choisir Basic</div>
        </div>
        <div class="price-card">
            <div class="price-name">💜 Pro</div>
            <div class="price-amount">249$<span class="mo">/mois</span></div>
            <div class="price-pkts">10 dossiers / jour</div>
            <ul class="price-feats">
                <li class="yes">CV personnalisé</li>
                <li class="yes">Lettre de motivation</li>
                <li class="yes">Messages LinkedIn</li>
                <li class="no">Guide d'entrevue</li>
                <li class="no">Note de remerciement</li>
                <li class="yes">Résumé hebdomadaire</li>
                <li class="yes">Support 48h</li>
                <li class="yes">2 MAJ CV / mois</li>
            </ul>
            <div class="btn-plan">Choisir Pro</div>
        </div>
        <div class="price-card popular">
            <div class="popular-tag">⭐ PLUS POPULAIRE</div>
            <div class="price-name">💚 Elite</div>
            <div class="price-amount">399$<span class="mo">/mois</span></div>
            <div class="price-pkts">15 dossiers / jour</div>
            <ul class="price-feats">
                <li class="yes">CV personnalisé</li>
                <li class="yes">Lettre de motivation</li>
                <li class="yes">Messages LinkedIn</li>
                <li class="yes">Guide d'entrevue complet</li>
                <li class="yes">Note de remerciement</li>
                <li class="yes">Résumé hebdomadaire</li>
                <li class="yes">Support 24h</li>
                <li class="yes">CV illimités</li>
            </ul>
            <div class="btn-plan orange">Choisir Elite →</div>
        </div>
        <div class="price-card">
            <div class="price-name">🏆 VIP</div>
            <div class="price-amount">599$<span class="mo">/mois</span></div>
            <div class="price-pkts">20 dossiers / jour</div>
            <ul class="price-feats">
                <li class="yes">Tout du plan Elite</li>
                <li class="yes">Support même jour</li>
                <li class="yes">Priorité traitement</li>
                <li class="yes">CV illimités</li>
                <li class="yes">Recherche entreprise</li>
                <li class="yes">Accompagnement dédié</li>
            </ul>
            <div class="btn-plan">Choisir VIP</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:40px'></div>", unsafe_allow_html=True)

    # Comparatif détaillé
    st.markdown("### 📊 Comparatif détaillé")
    import pandas as pd
    df_compare = pd.DataFrame({
        "Fonctionnalité": [
            "Dossiers / jour", "CV personnalisé", "Lettre de motivation",
            "Messages LinkedIn", "Guide d'entrevue", "Note de remerciement",
            "Résumé hebdomadaire", "MAJ CV / mois", "Support",
        ],
        "🆓 Trial": ["3", "✅", "✅", "❌", "❌", "❌", "❌", "1", "48h"],
        "💙 Basic": ["5", "✅", "✅", "❌", "❌", "❌", "❌", "1", "48h"],
        "💜 Pro": ["10", "✅", "✅", "✅", "❌", "❌", "✅", "2", "48h"],
        "💚 Elite ⭐": ["15", "✅", "✅", "✅", "✅", "✅", "✅", "∞", "24h"],
        "🏆 VIP": ["20", "✅", "✅", "✅", "✅", "✅", "✅", "∞", "Même jour"],
    })
    st.dataframe(df_compare, use_container_width=True, hide_index=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # Calculateur ROI
    st.markdown("### 🧮 Calculateur de ROI")
    col1, col2, col3 = st.columns(3)
    with col1:
        salaire = st.number_input("💰 Salaire annuel visé ($)", value=65000, step=5000)
    with col2:
        plan_choix = st.selectbox("📦 Plan choisi", ["basic ($149)", "pro ($249)", "elite ($399)", "vip ($599)"])
    with col3:
        semaines = st.slider("📅 Semaines avant emploi", 1, 26, 8)

    plan_cost = int(plan_choix.split("($")[1].replace(")", ""))
    total_cost = plan_cost * (semaines / 4.3)
    monthly_salary = salaire / 12
    roi = ((monthly_salary - plan_cost) / plan_cost) * 100

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("💸 Coût total Job Concierge", f"{total_cost:.0f}$")
    with col_b:
        st.metric("💵 Votre 1er mois de salaire", f"{monthly_salary:.0f}$")
    with col_c:
        st.metric("📈 ROI dès le 1er mois", f"{roi:.0f}%", "🚀" if roi > 0 else "")

    if roi > 0:
        st.success(f"✅ Dès votre 1er mois de salaire, votre investissement est remboursé {roi:.0f} fois!")
