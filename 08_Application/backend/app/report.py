from io import BytesIO
from datetime import datetime, timezone
from uuid import uuid4
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

def make_report(x,r):
    out=BytesIO(); navy=colors.HexColor('#192d69'); gray=colors.HexColor('#edf1f8')
    styles=getSampleStyleSheet(); body=ParagraphStyle('ReportBody',parent=styles['BodyText'],fontSize=9,leading=13,spaceAfter=5); heading=ParagraphStyle('Section',parent=styles['Heading2'],textColor=navy,fontSize=12,spaceBefore=12,spaceAfter=7)
    def p(v): return Paragraph(escape(str(v)),body)
    def pretty(v):
        labels={'not_anemic':'Normal (No Anemia)','mild':'Mild Anemia','moderate':'Moderate Anemia','severe':'Severe Anemia','undetermined':'Assessment inconclusive'}
        if v in labels: return labels[v]
        return str(v).replace('_',' ').capitalize() if v is not None else 'Not available'
    def table(rows,widths):
        t=Table([[p(v) for v in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),gray),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f8f9fc')]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.6,navy)]));return t
    story=[Paragraph('AnemoScan',styles['Title']),p('ADVANCED ANEMIA SCREENING & ASSESSMENT'),Paragraph('Anemia screening report',heading),p('Research prototype | Report ID: AS-'+uuid4().hex[:12].upper()),p(datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')),table([['Name','Age / gender','Pregnancy'],[x.name or 'Not provided',f'{x.age_years:g} years / {pretty(x.gender or x.sex)}',x.pregnancy+(f' / trimester {x.trimester}' if x.trimester else '')]],[190,160,149]),Paragraph('01  Laboratory measurements',heading)]
    limits=r.get('hemoglobin_cutoffs_g_dl'); iron=r['iron_assessment']; adult=18<=x.age_years<=65 and x.pregnancy!='yes' and (x.sex=='male' or x.pregnancy=='no'); mcv=(x.mcv_reference_low,x.mcv_reference_high) if x.mcv_reference_low is not None else (80,100) if adult else None
    rows=[['Parameter','Measured value','Interpretive reference','Finding']]
    for key,label,unit,ref,flag in [('hemoglobin','Hemoglobin','g/dL',f'Adjusted Hb below {limits[0]:g}' if limits else 'Not established','See integrated assessment'),('rbc_count','RBC','10^12/L','Use lab range',''),('mcv','MCV','fL',f'{mcv[0]:g} - {mcv[1]:g}' if mcv else 'Use lab range',pretty(r['mcv_pattern'])),('mch','MCH','pg','Use lab range',''),('mchc','MCHC','g/dL','Use lab range',''),('rdw_cv','RDW-CV','%','Use lab range',''),('ferritin','Ferritin','ng/mL',f'Below {iron["ferritin_cutoff_ng_ml"]:g}' if iron.get('ferritin_cutoff_ng_ml') is not None else 'Context required',''),('crp','CRP','mg/L','Context dependent',''),('tsat','TSAT','%','Below 20: reduced availability','')]:
        v=getattr(x,key);rows.append([label,f'{v:g} {unit}' if v is not None else 'Not available',ref,flag if v is not None else 'Not assessed'])
    story += [table(rows,[100,105,155,139]),p('Values transcribed by user; not independently measured. References are screening thresholds, not universal laboratory intervals.'),Paragraph('02  Integrated findings',heading),table([['Assessment','Result'],['Anemia severity',pretty(r['severity'])],['Morphology',pretty(r['mcv_pattern'])],['Iron assessment',pretty(iron['status'])],['Machine learning: BTT screening',pretty(r['btt_screening'].get('classification') or r['btt_screening']['status'])]],[165,334])]
    adj=r['hemoglobin_adjustment']
    story.append(p(f"Measured Hb: {adj['measured_g_dl']} g/dL; Hb after available adjustments: {adj['adjusted_g_dl']} g/dL. Provisional: {adj['provisional']}."))
    for v in [r.get('limitation'),r['btt_screening'].get('reason'),r['btt_screening'].get('notice'),*r['clinical_findings']]:
        if v: story.append(p(v))
    story += [Paragraph('03  Clinical context',heading),p('Symptoms reported: '+(', '.join(x.symptoms).replace('_',' ') or 'None reported; absence not confirmed')),p(f'Inflammation: {x.chronic_inflammation}; kidney disease: {x.kidney_disease}; heavy bleeding: {x.heavy_bleeding}'),Paragraph('04  Recommended next steps',heading)]
    for i,v in enumerate(r['suggested_next_steps'],1): story.append(p(f'{i}. {v}'))
    story += [Paragraph('References and limitations',heading),p(r['notice']),p('WHO hemoglobin guideline (2024): '+r['source']),p('WHO ferritin guidance: '+iron['source'])]
    def footer(c,d):
        c.setStrokeColor(navy);c.line(48,43,547,43);c.setFont('Helvetica',8);c.setFillColor(navy);c.drawString(48,30,'AnemoScan | Research screening | Confidential if identified');c.drawRightString(547,30,f'Page {d.page}')
    SimpleDocTemplate(out,pagesize=A4,leftMargin=48,rightMargin=48,topMargin=35,bottomMargin=58).build(story,onFirstPage=footer,onLaterPages=footer);return out.getvalue()
