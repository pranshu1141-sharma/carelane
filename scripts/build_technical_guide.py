"""Render the maintained implementation guide as a readable PDF."""
from pathlib import Path
from html import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

root = Path(__file__).resolve().parents[1]
output = root / 'output/report/Carelane_Technical_Presentation_Guide.pdf'
output.parent.mkdir(parents=True, exist_ok=True)
styles = getSampleStyleSheet()
styles['BodyText'].fontSize = 10
styles['BodyText'].leading = 15
styles['Heading1'].textColor = colors.HexColor('#193B3A')
styles['Heading2'].textColor = colors.HexColor('#247C70')
story = []
table = []
def paragraph(text):
    return Paragraph(escape(text.replace('`', '')), styles['BodyText'])
def flush_table():
    if not table: return
    count = len(table[0])
    t = Table([[paragraph(cell) for cell in row] for row in table], colWidths=[(A4[0]-96)/count]*count, repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E5F3EC')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#C7D9D0')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    story.extend([t, Spacer(1,12)])
    table.clear()
for line in (root/'docs/TECHNICAL_PRESENTATION_GUIDE.md').read_text(encoding='utf-8-sig').splitlines():
    if line.startswith('|'):
        cells=[v.strip() for v in line.strip('|').split('|')]
        if not all(set(v)<=set('-: ') for v in cells): table.append(cells)
        continue
    flush_table()
    if not line.strip(): story.append(Spacer(1,8))
    elif line.startswith('# '): story.append(Paragraph(escape(line[2:]),styles['Title']))
    elif line.startswith('## '): story.append(Paragraph(escape(line[3:]),styles['Heading2']))
    else: story.append(paragraph(line))
flush_table()
def footer(canvas, document):
    canvas.setFont('Helvetica',8)
    canvas.setFillColor(colors.HexColor('#526A65'))
    canvas.drawString(48,24,'Carelane · Technical presentation guide · 17 November 2026')
    canvas.drawRightString(A4[0]-48,24,str(document.page))
SimpleDocTemplate(str(output),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=44,bottomMargin=44).build(story,onFirstPage=footer,onLaterPages=footer)
print(output)
