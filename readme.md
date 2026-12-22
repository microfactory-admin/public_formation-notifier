Version publique
# Notifieur de nouvelles formations sur slack
mise à jour : 22/12/2026 par Vivien Perrot

Ce script python va aller chercher sur la page https://www.microfactory.be/event chaque nouvelle formation ajoutée. Quand une nouvelle formation est détectée elle est ajoutée dans le _seen.js_ et publiée dans un message contenant le titre, la date, et le lien de la formation dans le Slack *Micro Factory*.

Le script est lancé toutes les heures sur une automation Cron-Job grâce à l'API github.
Lien dud dashboard Cron-Job -> https://console.cron-job.org/dashboard
