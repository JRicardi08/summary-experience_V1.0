
Directional Drilling Experience Tracker

This project started because I wanted a clean, dedicated way to track my days on rig, well types, BHA tools, and clients throughout my career as a Directional Drilling Engineer.
It is designed to be simple and practical: input the operational details for each well section into the desktop app, and your complete drilling logbook is stored locally in SQLite—ready to filter, visualize, and export. I am also integrating an LLM-powered AI Assistant so you can ask questions directly in natural language and analyze your career data effortlessly.

Key Features

• Structured Drilling Logbook: Track Date In / Date Out, auto-calculated Days on Job, Rig Name, Well Name, Job Number, Client, Well Type, Section Size (in), Section Type, Tool Category, Specific Tool, Service, Reservoir, DDI, and technical Notes.
• Interactive Analytics (In Progress): Visual breakdowns of rig days, clients, hole sections, and DDI complexity using Plotly.
• AI Career Assistant (In Progress): Ask natural-language questions against your drilling database using an OpenAI-compatible LLM endpoint (NVIDIA NIM).
• One-Click Exports: Export filtered records directly to PDF or Excel for CV updates and operational summaries.

Tech Stack

• Frontend / Desktop UI: Python & Flet
• Database: SQLite3
• Analytics & Exports: Plotly, Pandas, OpenPyXL, FPDF2
• AI Integration: NVIDIA NIM (OpenAI-compatible API)

Quick Start

bash
# 1. Clone the repository
git clone https://github.com/JRicardi08/summary-experience_V1.0.git
cd summary-experience_V1.0

# 2. Create and activate the virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies and run the app
pip install -r requirements.txt
python main.py
Usa el código con precaución.