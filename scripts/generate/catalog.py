"""Hand-curated building blocks. Every skill label must exist in ESCO v1.1.1 (checked at load)."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *

# archetype: (ESCO occupation, team role, core skills, wider skills)
ARCH = {
 "web": ("web developer", "backend_developer", ["web programming", "debug software", "JavaScript", "use software design patterns", "tools for software configuration management", "PHP"],
         ["TypeScript", "WordPress", "provide technical documentation", "web application security threats", "develop software prototype", "JavaScript Framework"]),
 "ui": ("user interface designer", "frontend_designer", ["design user interface", "create website wireframe", "application usability", "software UI design patterns", "ICT accessibility standards", "translate requirements into visual design"],
        ["Adobe Illustrator", "design graphics", "JavaScript", "human-computer interaction", "interact with users to gather requirements", "draw design sketches"]),
 "mobile": ("mobile application developer", "mobile_developer", ["mobile operating systems", "debug software", "Swift (computer programming)", "Java (computer programming)", "mobile device software frameworks", "develop software prototype"],
        ["Xcode", "Objective-C", "use software libraries", "Internet of Things", "collect customer feedback on applications", "augmented reality"]),
 "datasci": ("data scientist", "data_scientist", ["statistics", "data mining", "data models", "build recommender systems", "perform data cleansing", "use databases"],
        ["Hadoop", "business intelligence", "visual presentation techniques", "draft scientific or academic papers and technical documentation", "unstructured data", "query languages"]),
 "dataan": ("data analyst", "data_analyst", ["business intelligence", "apply statistical analysis techniques", "query languages", "perform data cleansing", "deliver visual presentation of data", "use spreadsheets software"],
        ["web analytics", "analyse big data", "report analysis results", "data quality assessment", "database", "cloud technologies"]),
 "cv": ("computer vision engineer", "ml_engineer", ["machine learning", "digital image processing", "Python (computer programming)", "principles of artificial intelligence", "deep learning", "develop data processing applications"],
        ["statistics", "signal processing", "use software libraries", "perform dimensionality reduction", "define technical requirements", "conduct literature research"]),
 "sec": ("ethical hacker", "security_engineer", ["perform ICT security testing", "attack vectors", "penetration testing tool", "identify ICT security risks", "cyber attack counter-measures", "Kali Linux"],
        ["Wireshark", "ICT encryption", "implement a firewall", "computer forensics", "execute ICT audits", "information confidentiality"]),
 "cloud": ("cloud engineer", "cloud_engineer", ["design cloud architecture", "cloud technologies", "deploy cloud resource", "automate cloud tasks", "Python (computer programming)", "cloud monitoring and reporting"],
        ["cyber security", "operating systems", "design cloud networks", "respond to incidents in cloud", "manage cloud data and storage", "analyse business requirements"]),
 "iot": ("embedded systems software developer", "hardware_developer", ["embedded systems", "C++", "Internet of Things", "develop ICT device driver", "debug software", "develop software prototype"],
        ["Assembly (computer programming)", "Python (computer programming)", "MATLAB", "create flowchart diagram", "interpret technical texts", "use software libraries"]),
 "uxr": ("user experience analyst", "ux_researcher", ["conduct research interview", "assess users' interaction with ICT applications", "measure software usability", "conduct qualitative research", "application usability", "use experience map"],
        ["cognitive psychology", "conduct quantitative research", "measure customer feedback", "create website wireframe", "report analysis results", "perform market research"]),
 "graphic": ("graphic designer", "graphic_designer", ["graphic design", "Adobe Photoshop", "Adobe Illustrator", "design graphics", "follow a brief", "develop creative ideas"],
        ["motion graphics", "photography", "desktop publishing", "create animated narratives", "3D modelling", "design prototypes"]),
 "pm": ("product manager", "product_lead", ["plan product management", "market research", "develop business plans", "identify market niches", "develop new products", "pricing strategies"],
        ["track key performance indicators", "web analytics", "develop communications strategies", "design customer experiences", "perform market research", "apply strategic thinking"]),
 "ictpm": ("ICT project manager", "project_coordinator", ["ICT project management", "perform risk analysis", "manage budgets", "Agile project management", "perform resource planning", "estimate duration of work"],
        ["apply conflict management", "create project specifications", "DevOps", "quality standards", "organise project meetings", "coach employees"]),
 "mkt": ("digital marketing manager", "marketing_lead", ["digital marketing techniques", "plan digital marketing", "social media management", "conduct search engine optimisation", "content marketing strategy", "web analytics"],
        ["pay-per-click", "execute email marketing", "set brand positioning", "perform market research", "carry out event management", "data protection"]),
 "biz": ("business analyst", "business_analyst", ["business analysis", "business process modelling", "analyse business plans", "risk management", "interpret financial statements", "market research"],
        ["business intelligence", "conduct qualitative research", "quality standards", "propose ICT solutions to business problems", "liaise with managers", "report analysis results"]),
 "scm": ("supply chain manager", "logistics_specialist", ["supply chain management", "manage inventory", "supplier management", "analyse supply chain strategies", "assess supplier risks", "forecast products' demand"],
        ["warehouse operations", "statistics", "manage budgets", "negotiate sales contracts", "multimodal transport logistics", "apply change management"]),
}
FIRST = ["Abdulrahman", "Reem", "Faisal", "Noura", "Turki", "Lama", "Majed", "Hessa", "Saud", "Ghada", "Yazeed", "Amal", "Khalid", "Shahad", "Omar", "Dana", "Bandar", "Rawan", "Hatim", "Joud",
         "Anas", "Wejdan", "Rakan", "Sara", "Mishal", "Hind", "Ziyad", "Areej", "Nawaf", "Maha", "Priya", "Daniel", "Aisha", "Bilal", "Elena", "Kofi"]
LAST = ["Al-Nakheel", "Al-Rawabi", "Al-Wadi", "Al-Sahari", "Al-Jabal", "Al-Marjan", "Al-Bayan", "Al-Fanar", "Al-Rimal", "Al-Sadeem", "Al-Ghaim", "Al-Barq", "Al-Naseem", "Al-Durra", "Al-Maha", "Al-Yamam"]
CITY = ["Riyadh", "Jeddah", "Dammam", "Al Khobar", "Madinah", "Abha", "Tabuk", "Buraydah"]
ORG = ["Sadeem Labs", "Rimal Logistics", "Wadi Health Tech", "Marjan Studio", "Fanar Energy Services", "Nakheel Data", "Barq Mobility", "Durra Finance", "Yamam Agritech", "Bayan Learning", "Naseem Travel", "Jabal Robotics",
       "Ghaim Cloud", "Sahari Retail", "Rawabi Foods", "Maha Media"]
THEME = [("smart pilgrimage crowd support", "reduce waiting time at transport hubs"), ("water conservation in farms", "cut irrigation waste with live readings"), ("clinic appointment access", "reduce missed appointments"),
         ("heritage tourism guides", "help visitors explore old towns"), ("energy use at home", "help households lower peak consumption"), ("last-mile delivery", "shorten delivery times in new districts"),
         ("student career discovery", "connect students with suitable internships"), ("food surplus sharing", "redirect surplus meals safely"), ("road safety", "flag dangerous junctions early"), ("Arabic learning tools", "make reading practice engaging"),
         ("small business bookkeeping", "simplify daily accounts"), ("desert reforestation monitoring", "track seedling survival")]
SLOTS = ["sun_eve", "mon_eve", "tue_eve", "wed_eve", "thu_eve", "fri_day", "sat_day"]
GOALS = {"earn_income": "take on paid work", "learn_ai": "gain hands-on AI experience", "build_portfolio": "build a public portfolio", "start_company": "find co-founders for a start-up",
         "win_prizes": "compete seriously in hackathons", "career_change": "move into a new professional field", "community_impact": "work on projects with social impact"}
_LAB = None


def esco_index():
    global _LAB
    if _LAB is None:
        _LAB = {s["label"]: s["skill_id"] for s in read_jsonl(REFERENCE / "esco_v1.1.1/skills.jsonl.gz")}
        missing = {l for _, _, c, w in ARCH.values() for l in c + w if l not in _LAB}
        assert not missing, f"not ESCO labels: {missing}"
    return _LAB


def occupation_ids():
    return {o["label"]: o["occupation_id"] for o in read_jsonl(REFERENCE / "esco_v1.1.1/occupations.jsonl.gz")}


def surface(label):
    return re.sub(r" \(computer programming\)$", "", label)


def custom_prov(oid, split, *, origin="rule_generated_from_model_authored_templates", annotation="deterministic_rules", status="automated_checks_passed_human_review_pending", tf=(), **k):
    return provenance("pmad_custom", oid, split, origin=origin, annotation=annotation, status=status, transformations=list(tf), **k)
