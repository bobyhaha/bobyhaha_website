"""Build the one-page public CV with 'python scripts/cv.py' (requires reportlab).

The website serves static/cv.pdf. Keep its two older tracked downloads in sync
for people who use the original links. No Python is needed in the Pages build.
"""
from io import BytesIO
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://bobyhaha.github.io/bobyhaha_website/'
GITHUB = 'https://github.com/bobyhaha'
LINKEDIN = 'https://www.linkedin.com/in/baiyu-zhu-9a66b633a/'
EMAIL = 'baiyuzhu@mit.edu'
UPDATED = 'December 2026'

# Entries contain the institution or title, role, date, description and optional link.
EDUCATION = (
    'Massachusetts Institute of Technology', 'Cambridge, MA', 'Expected May 2027',
    'Double major in physics and mathematics   ·   GPA 4.9/5.0\n'
    'Graduate coursework includes Quantum Field Theory I and II, Statistical Field Theory, Algebraic Topology, '
    'Machine Learning, Deep Learning, and Inference and Information Theory.',
)
RESEARCH = [
    ('Harvard University', 'Undergraduate researcher with Yilun Du', 'Aug 2026 - present',
     'Lead a study of self-organization in multi-agent systems. Test whether agents that revise how they '
     'divide work outperform teams with fixed rules at the same compute budget.'),
    ('MIT', 'Undergraduate researcher with Paul Liang', 'Aug 2026 - present',
     'Build tools that let AI agents design, run and evaluate machine learning experiments. Track how agents '
     'share findings and use one another’s results as teams grow.'),
    ('Tsinghua University', 'Researcher with Ziming Liu', 'Feb 2026 - present',
     'Study neural network interpretability, focusing on how learned representations change during training.'),
    ('Shanghai Qi Zhi Institute', 'Research intern', 'Jul - Aug 2026',
     'Built tools for language models to run, evaluate and refine machine learning experiments.'),
    ('MIT', 'Undergraduate researcher with Liang Fu', 'Jan - Aug 2025',
     'Modeled quantum many-body systems with FermiNet. Implemented numerical methods in JAX to '
     'study how electrons form Cooper pairs in superconductors.'),
]
WORK = [
    ('Steps Towards Artificial Collective Intelligence', 'Research essay', 'Nov 2026',
     'Zhenting Qi, Baiyu Zhu, Bowen Yu, Guowei Xu, Xingjian Bai, Qiyao Liang, Fuming Yang and Yilun Du.',
     'https://zhentingqi.github.io/blogs/steps-towards-artificial-collective-intelligence/'),
    ('AlphaTeam', 'Research software', '2026',
     'Built a simulator where agents form overlapping groups, choose delegates and write their own rules.', GITHUB + '/AlphaTeam'),
    ('Features in the residual stream', 'Interactive essay', 'May 2026',
     'Tested two transformers to see how often an input’s five nearest neighbors included its negative. '
     'This happened for 926 of 1,000 inputs on the squaring task and 5 of 1,000 on the Gaussian task.',
     SITE + 'notes/features-in-the-residual-stream/'),
]
HONORS = [
    ('National exam qualifier, U.S. National Chemistry Olympiad', '2023'),
    ('U.S. Physics Olympiad gold medalist, selected for the U.S. Physics Team Training Camp', '2022'),
]
SKILLS = 'Python, PyTorch, JAX, Hugging Face and reinforcement learning'
LANGUAGES = 'Chinese and Japanese'

INK, BODY, MUTED, BLUE, RULE = map(HexColor, ('#18191d', '#303641', '#4e5968', '#1b49c4', '#bcc9df'))
LEFT, RIGHT = 39, letter[0] - 39


def font(name, fallback):
    path = Path('/System/Library/Fonts/Supplemental') / (name + '.ttf')
    if not path.exists():
        return fallback
    pdfmetrics.registerFont(TTFont(name, str(path)))
    return name


SERIF = font('Georgia', 'Times-Roman')
TITLE = font('Georgia Bold', 'Times-Bold')
TEXT = font('Arial', 'Helvetica')
BOLD = font('Arial Bold', 'Helvetica-Bold')


def render():
    data = BytesIO()
    c = Canvas(data, pagesize=letter, lang='en-US')
    c.setTitle('Baiyu Zhu | Curriculum Vitae')
    c.setAuthor('Baiyu Zhu')
    c.setCreator('Baiyu Zhu')
    c.setSubject(f'Research and education, {UPDATED}')

    def write(x, y, s, face=TEXT, size=10.8, color=BODY, *, right=False, url=None):
        width = pdfmetrics.stringWidth(s, face, size)
        if right:
            x -= width
        if x < LEFT - 0.01 or x + width > RIGHT + 0.01:
            raise ValueError(f'Text outside page margins: {s}')
        c.setFillColor(BLUE if url else color)
        c.setFont(face, size)
        c.drawString(x, y, s)
        if url:
            c.linkURL(url, (x, y - 3, x + width, y + size), thickness=0)
        return x if right else x + width

    def section(s, y):
        end = write(LEFT, y, s.upper(), BOLD, 10, BLUE)
        c.setLineWidth(0.65)
        c.setStrokeColor(RULE)
        c.line(end + 11, y + 3.6, RIGHT, y + 3.6)
        return y - 20.5

    def entry(y, heading, role, date, body, link=None):
        end = write(LEFT, y, heading, TITLE, 11.5, INK, url=link)
        end = write(end + 6, y, '·  ' + role, TEXT, 10.2, MUTED)
        start = write(RIGHT, y, date, TEXT, 9.9, MUTED, right=True)
        if end + 9 > start:
            raise ValueError(f'Heading too long: {heading}')
        y -= 16
        for line in simpleSplit(body, TEXT, 10.8, RIGHT - LEFT):
            write(LEFT, y, line)
            y -= 14.2
        return y - 11.5

    write(LEFT, 736, 'Baiyu Zhu', SERIF, 34, INK)
    write(LEFT, 716, 'Multi-agent systems, interpretability and theoretical physics', TEXT, 11, MUTED)
    write(RIGHT, 738, EMAIL, TEXT, 11, url='mailto:' + EMAIL, right=True)
    x = RIGHT
    for label, address in [('LinkedIn', LINKEDIN), ('GitHub', GITHUB), ('Website', SITE)]:
        x = write(x, 719, label, TEXT, 10.5, url=address, right=True) - 16

    y = section('Education', 687)
    y = entry(y, *EDUCATION)
    y = section('Research experience', y - 6)
    for row in RESEARCH:
        y = entry(y, *row)
    y = section('Selected writing and software', y - 6)
    for row in WORK:
        y = entry(y, *row)
    y = section('Honors', y - 6)
    for name, date in HONORS:
        write(LEFT, y, name)
        write(RIGHT, y, date, TEXT, 9.9, MUTED, right=True)
        y -= 16
    y = section('Skills and languages', y - 14)
    write(LEFT, y, SKILLS)
    write(RIGHT, y, LANGUAGES, right=True)
    if y < 58:
        raise ValueError(f'CV overflows the page (last baseline {y:.1f})')
    write(RIGHT, 29, 'Updated ' + UPDATED, TEXT, 9.1, MUTED, right=True)
    c.showPage()
    c.save()
    return data.getvalue()


if __name__ == '__main__':
    pdf = render()
    for dest in ('static/cv.pdf', 'public/cv.pdf', 'public/Baiyu_Zhu_s_Resume-8.pdf'):
        (ROOT / dest).parent.mkdir(exist_ok=True)
        (ROOT / dest).write_bytes(pdf)
