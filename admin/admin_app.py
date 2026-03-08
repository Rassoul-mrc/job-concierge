# -*- coding: utf-8 -*-
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, render_template_string, jsonify, request, redirect, url_for
from app.user_manager import get_all_users, get_stats, update_user, find_user_by_id
from app.utils import logger, get_today_str
from config.plans import PLANS

app = Flask(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# TEMPLATE HTML ADMIN
# ─────────────────────────────────────────────────────────────────────────────

ADMIN_TEMPLATE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Job Concierge — Admin</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: Arial, sans-serif; background: #f0f4f8; color: #333; }
  .sidebar { width: 240px; background: #003366; height: 100vh; position: fixed; padding: 0; }
  .sidebar-logo { padding: 28px 20px; border-bottom: 1px solid rgba(255,255,255,0.1); }
  .sidebar-logo h1 { color: white; font-size: 18px; }
  .sidebar-logo span { color: #14B8A6; font-size: 13px; }
  .sidebar nav a { display: block; color: rgba(255,255,255,0.8); padding: 14px 20px; text-decoration: none; font-size: 14px; transition: all 0.2s; }
  .sidebar nav a:hover, .sidebar nav a.active { background: rgba(20,184,166,0.2); color: #14B8A6; border-left: 3px solid #14B8A6; }
  .main { margin-left: 240px; padding: 30px; }
  .page-title { font-size: 24px; color: #003366; font-weight: bold; margin-bottom: 24px; }
  .stats-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; margin-bottom: 32px; }
  .stat-card { background: white; border-radius: 10px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); border-top: 4px solid #14B8A6; }
  .stat-card.orange { border-top-color: #F97316; }
  .stat-card.navy { border-top-color: #003366; }
  .stat-label { font-size: 12px; color: #888; text-transform: uppercase; letter-spacing: 1px; }
  .stat-value { font-size: 32px; font-weight: bold; color: #003366; margin: 8px 0 0; }
  .card { background: white; border-radius: 10px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); margin-bottom: 24px; }
  .card h3 { font-size: 16px; color: #003366; margin-bottom: 16px; padding-bottom: 12px; border-bottom: 2px solid #f0f0f0; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th { background: #14B8A6; color: white; padding: 12px 16px; text-align: left; font-weight: 600; }
  td { padding: 12px 16px; border-bottom: 1px solid #f0f0f0; vertical-align: middle; }
  tr:hover td { background: #f8fffe; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: bold; }
  .badge-active { background: #d4edda; color: #155724; }
  .badge-trial { background: #fff3cd; color: #856404; }
  .badge-expired { background: #f8d7da; color: #721c24; }
  .badge-paused { background: #d1ecf1; color: #0c5460; }
  .plan-basic { background: #e3f2fd; color: #1565c0; }
  .plan-pro { background: #f3e5f5; color: #6a1b9a; }
  .plan-elite { background: #e8f5e9; color: #2e7d32; }
  .plan-vip { background: #fff8e1; color: #f57f17; }
  .plan-trial { background: #fce4ec; color: #880e4f; }
  .btn { padding: 6px 14px; border-radius: 6px; border: none; cursor: pointer; font-size: 12px; font-weight: bold; }
  .btn-pause { background: #fff3cd; color: #856404; }
  .btn-cancel { background: #f8d7da; color: #721c24; }
  .btn-activate { background: #d4edda; color: #155724; }
  .search-bar { display: flex; gap: 12px; margin-bottom: 20px; }
  .search-bar input { flex: 1; padding: 10px 16px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
  .search-bar select { padding: 10px 16px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
</style>
</head>
<body>
<div class="sidebar">
  <div class="sidebar-logo">
    <h1>Job Concierge</h1>
    <span>Admin Dashboard</span>
  </div>
  <nav>
    <a href="/" class="active">📊 Vue d'ensemble</a>
    <a href="/users">👥 Utilisateurs</a>
    <a href="/logs">📋 Logs</a>
    <a href="/plans">💰 Plans</a>
  </nav>
</div>
<div class="main">
  <div class="page-title">📊 Vue d'ensemble</div>

  <div class="stats-grid">
    <div class="stat-card">
      <div class="stat-label">Total utilisateurs</div>
      <div class="stat-value">{{ stats.total_users }}</div>
    </div>
    <div class="stat-card orange">
      <div class="stat-label">Utilisateurs actifs</div>
      <div class="stat-value">{{ stats.active_users }}</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">Essais gratuits</div>
      <div class="stat-value">{{ stats.trial_users }}</div>
    </div>
    <div class="stat-card navy">
      <div class="stat-label">Clients payants</div>
      <div class="stat-value">{{ stats.paid_users }}</div>
    </div>
    <div class="stat-card orange">
      <div class="stat-label">Dossiers générés</div>
      <div class="stat-value">{{ stats.total_packets }}</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">MRR estimé</div>
      <div class="stat-value">${{ mrr }}$</div>
    </div>
  </div>

  <div class="card">
    <h3>📈 Distribution des plans</h3>
    <div style="display:flex;gap:16px;flex-wrap:wrap;">
      {% for plan, count in stats.plan_distribution.items() %}
      <div style="text-align:center;padding:16px 24px;background:#f8f9fa;border-radius:8px;min-width:100px;">
        <div style="font-size:24px;font-weight:bold;color:#003366;">{{ count }}</div>
        <div style="font-size:12px;color:#888;margin-top:4px;">{{ plan.upper() }}</div>
      </div>
      {% endfor %}
    </div>
  </div>

  <div class="card">
    <h3>👥 Utilisateurs récents</h3>
    <table>
      <thead><tr>
        <th>ID</th><th>Nom</th><th>Email</th><th>Plan</th>
        <th>Statut</th><th>Dossiers</th><th>Inscrit le</th>
      </tr></thead>
      <tbody>
        {% for user in users[:10] %}
        <tr>
          <td><code>{{ user.user_id }}</code></td>
          <td>{{ user.name }}</td>
          <td>{{ user.email }}</td>
          <td><span class="badge plan-{{ user.plan }}">{{ user.plan.upper() }}</span></td>
          <td><span class="badge badge-{{ user.status }}">{{ user.status }}</span></td>
          <td>{{ user.total_packets or 0 }}</td>
          <td>{{ (user.created_at or '')[:10] }}</td>
        </tr>
        {% else %}
        <tr><td colspan="7" style="text-align:center;color:#888;">Aucun utilisateur</td></tr>
        {% endfor %}
      </tbody>
    </table>
    <div style="margin-top:16px;text-align:right;">
      <a href="/users" style="color:#14B8A6;font-size:13px;">Voir tous les utilisateurs →</a>
    </div>
  </div>
</div>
</body></html>"""

USERS_TEMPLATE = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<title>Job Concierge — Utilisateurs</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: Arial, sans-serif; background: #f0f4f8; color: #333; }
  .sidebar { width: 240px; background: #003366; height: 100vh; position: fixed; }
  .sidebar-logo { padding: 28px 20px; border-bottom: 1px solid rgba(255,255,255,0.1); }
  .sidebar-logo h1 { color: white; font-size: 18px; }
  .sidebar-logo span { color: #14B8A6; font-size: 13px; }
  .sidebar nav a { display: block; color: rgba(255,255,255,0.8); padding: 14px 20px; text-decoration: none; font-size: 14px; }
  .sidebar nav a:hover, .sidebar nav a.active { background: rgba(20,184,166,0.2); color: #14B8A6; }
  .main { margin-left: 240px; padding: 30px; }
  .page-title { font-size: 24px; color: #003366; font-weight: bold; margin-bottom: 24px; }
  .card { background: white; border-radius: 10px; padding: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th { background: #14B8A6; color: white; padding: 12px 16px; text-align: left; }
  td { padding: 12px 16px; border-bottom: 1px solid #f0f0f0; }
  tr:hover td { background: #f8fffe; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 20px; font-size: 11px; font-weight: bold; }
  .badge-active { background: #d4edda; color: #155724; }
  .badge-trial { background: #fff3cd; color: #856404; }
  .badge-expired { background: #f8d7da; color: #721c24; }
  .plan-basic { background: #e3f2fd; color: #1565c0; }
  .plan-pro { background: #f3e5f5; color: #6a1b9a; }
  .plan-elite { background: #e8f5e9; color: #2e7d32; }
  .plan-vip { background: #fff8e1; color: #f57f17; }
  .plan-trial { background: #fce4ec; color: #880e4f; }
  .btn { padding: 5px 12px; border-radius: 4px; border: none; cursor: pointer; font-size: 11px; margin: 2px; }
  .btn-pause { background: #fff3cd; color: #856404; }
  .btn-cancel { background: #f8d7da; color: #721c24; }
  .btn-activate { background: #d4edda; color: #155724; }
</style>
</head>
<body>
<div class="sidebar">
  <div class="sidebar-logo"><h1>Job Concierge</h1><span>Admin Dashboard</span></div>
  <nav>
    <a href="/">📊 Vue d'ensemble</a>
    <a href="/users" class="active">👥 Utilisateurs</a>
    <a href="/logs">📋 Logs</a>
    <a href="/plans">💰 Plans</a>
  </nav>
</div>
<div class="main">
  <div class="page-title">👥 Gestion des utilisateurs ({{ users|length }})</div>
  <div class="card">
    <table>
      <thead><tr>
        <th>ID</th><th>Nom</th><th>Email</th><th>Plan</th>
        <th>Statut</th><th>Dossiers/Jour</th><th>Total</th>
        <th>Inscrit le</th><th>Actions</th>
      </tr></thead>
      <tbody>
        {% for user in users %}
        <tr>
          <td><code>{{ user.user_id }}</code></td>
          <td>{{ user.name }}</td>
          <td>{{ user.email }}</td>
          <td><span class="badge plan-{{ user.plan }}">{{ user.plan.upper() }}</span></td>
          <td><span class="badge badge-{{ user.status }}">{{ user.status }}</span></td>
          <td>{{ user.packets_today or 0 }}</td>
          <td>{{ user.total_packets or 0 }}</td>
          <td>{{ (user.created_at or '')[:10] }}</td>
          <td>
            <form method="post" action="/user/{{ user.user_id }}/action" style="display:inline">
              <button class="btn btn-pause" name="action" value="pause">Pause</button>
              <button class="btn btn-activate" name="action" value="activate">Activer</button>
              <button class="btn btn-cancel" name="action" value="cancel" onclick="return confirm('Confirmer?')">Annuler</button>
            </form>
          </td>
        </tr>
        {% else %}
        <tr><td colspan="9" style="text-align:center;color:#888;padding:40px;">Aucun utilisateur</td></tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
</div>
</body></html>"""


@app.route("/")
def dashboard():
    stats = get_stats()
    users = get_all_users()
    # Calculer MRR
    mrr = 0
    plan_prices = {"basic": 149, "pro": 249, "elite": 399, "vip": 599}
    for u in users:
        if u.get("status") == "active" and u.get("plan") in plan_prices:
            mrr += plan_prices[u["plan"]]
    return render_template_string(ADMIN_TEMPLATE, stats=stats, users=users, mrr=mrr)


@app.route("/users")
def users_page():
    users = get_all_users()
    return render_template_string(USERS_TEMPLATE, users=users)


@app.route("/user/<user_id>/action", methods=["POST"])
def user_action(user_id):
    action = request.form.get("action")
    status_map = {"pause": "paused", "activate": "active", "cancel": "cancelled"}
    if action in status_map:
        update_user(user_id, {"status": status_map[action]})
        logger.info(f"Admin: {action} sur user {user_id}")
    return redirect(url_for("users_page"))


@app.route("/api/stats")
def api_stats():
    return jsonify(get_stats())


@app.route("/api/users")
def api_users():
    return jsonify(get_all_users())


@app.route("/logs")
def logs_page():
    from config.settings import LOGS_DIR
    today = get_today_str()
    log_file = os.path.join(LOGS_DIR, f"{today}.log")
    log_content = ""
    if os.path.exists(log_file):
        with open(log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            log_content = "".join(lines[-200:])  # Dernières 200 lignes
    return f"""<pre style="font-family:monospace;font-size:12px;background:#1e1e1e;color:#d4d4d4;
    padding:20px;min-height:100vh;white-space:pre-wrap;">{log_content or 'Aucun log disponible'}</pre>"""


@app.route("/plans")
def plans_page():
    plans_html = ""
    for key, plan in PLANS.items():
        if key == "trial":
            continue
        features_html = "".join([
            f'<li style="color:{"#155724" if v else "#721c24"}">'
            f'{"✅" if v else "❌"} {k.replace("_", " ").title()}</li>'
            for k, v in plan.get("features", {}).items()
        ])
        plans_html += f"""
        <div style="background:white;border-radius:10px;padding:24px;box-shadow:0 2px 8px rgba(0,0,0,0.06);min-width:200px;">
            <h3 style="color:#003366">{plan['name']}</h3>
            <div style="font-size:28px;font-weight:bold;color:#14B8A6">${plan['price_monthly']}/mois</div>
            <div style="color:#888;margin:8px 0">{plan['packets_per_day']} dossiers/jour</div>
            <ul style="list-style:none;padding:0;margin-top:12px;font-size:13px;">{features_html}</ul>
        </div>"""

    return f"""<div style="font-family:Arial;padding:30px;margin-left:240px;background:#f0f4f8;min-height:100vh;">
        <h2 style="color:#003366;margin-bottom:24px">💰 Plans d'abonnement</h2>
        <div style="display:flex;gap:20px;flex-wrap:wrap;">{plans_html}</div>
    </div>"""


if __name__ == "__main__":
    print("🔧 Admin Dashboard: http://localhost:5000")
    app.run(debug=True, port=5000)
