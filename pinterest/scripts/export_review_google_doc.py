"""Build a native-structure Word intermediate for Google Docs conversion."""
import json
import re
from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'outputs/pinterest-product-review-2026-12-03'

def main():
    snapshot=json.loads((OUT/'html-report/src/data.json').read_text())
    source=(ROOT/'pinterest/review-report/ReportContent.jsx').read_text()
    narratives={key:json.loads(value) for key,value in re.findall(r'<RichNarrative id="([^"]+)" value=\{("(?:[^"\\]|\\.)*")\}',source)}
    doc=Document();section=doc.sections[0]
    section.page_width=Inches(8.5);section.page_height=Inches(11)
    section.top_margin=section.bottom_margin=Inches(.7)
    section.left_margin=section.right_margin=Inches(.7)
    for name,size in [('Normal',11),('Title',22),('Subtitle',13),('Heading 1',18),('Heading 2',16)]:
        style=doc.styles[name];style.font.name='Arial';style.font.size=Pt(size);style.font.color.rgb=RGBColor(0,0,0)
    doc.styles['Normal'].paragraph_format.space_after=Pt(6)
    doc.styles['Normal'].paragraph_format.line_spacing=1.08
    doc.add_paragraph('Pinterest product review and ROAS comparison','Title')
    doc.add_paragraph('September 4 to December 2 2026','Subtitle')
    doc.add_paragraph('Updated December 3, 2026. The report covers the catalog product review, Shopify sales follow-up, approved channel removals, and historical account ROAS comparison.')
    def paragraph(text,style=None):
        p=doc.add_paragraph(style=style)
        for i,part in enumerate(text.split('**')):
            run=p.add_run(part);run.bold=bool(i%2)
        return p
    def prose(key):
        for block in narratives[key].split('\n\n'):
            if block.startswith('## '):paragraph(block[3:],'Heading 1')
            else:paragraph(block)
    def link(p,label,url):
        a=OxmlElement('w:hyperlink');a.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
        r=OxmlElement('w:r');pr=OxmlElement('w:rPr');color=OxmlElement('w:color');color.set(qn('w:val'),'0563C1');pr.append(color)
        underline=OxmlElement('w:u');underline.set(qn('w:val'),'single');pr.append(underline)
        size=OxmlElement('w:sz');size.set(qn('w:val'),'18');pr.append(size);r.append(pr)
        t=OxmlElement('w:t');t.text=label;r.append(t);a.append(r);p._p.append(a)
    def table(headers,rows,widths):
        t=doc.add_table(rows=1,cols=len(headers));t.autofit=False
        for col,w in zip(t.columns,widths):col.width=Inches(w)
        header=t.rows[0]._tr.get_or_add_trPr();repeat=OxmlElement('w:tblHeader');header.append(repeat)
        for i,h in enumerate(headers):t.rows[0].cells[i].text=h
        for row in rows:
            cells=t.add_row().cells
            for i,value in enumerate(row):
                p=cells[i].paragraphs[0]
                if isinstance(value,tuple):link(p,*value)
                else:p.add_run(str(value))
        for ri,row in enumerate(t.rows):
            pr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');pr.append(cant)
            for ci,cell in enumerate(row.cells):
                cell.width=Inches(widths[ci]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
                cp=cell._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
                for edge in ['top','left','bottom','right']:
                    el=OxmlElement('w:'+edge);el.set(qn('w:val'),'single');el.set(qn('w:sz'),'4');el.set(qn('w:color'),'D9D9D9');b.append(el)
                cp.append(b);m=OxmlElement('w:tcMar')
                for edge in ['top','left','bottom','right']:
                    el=OxmlElement('w:'+edge);el.set(qn('w:w'),'70');el.set(qn('w:type'),'dxa');m.append(el)
                cp.append(m)
                shade=OxmlElement('w:shd');shade.set(qn('w:fill'),'DDE8F0' if ri==0 else ('F4F7FA' if ri%2==0 else 'FFFFFF'));cp.append(shade)
                for p in cell.paragraphs:
                    p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(3)
                    p.paragraph_format.line_spacing=1
                    p.alignment=WD_ALIGN_PARAGRAPH.LEFT if ci==0 else WD_ALIGN_PARAGRAPH.RIGHT
                    for r in p.runs:r.font.size=Pt(9);r.bold=ri==0
        doc.add_paragraph()
    money=lambda v:'n.a.' if v is None else f'${v:,.2f}'
    products=snapshot['queries']['products']['rows'];shopify=snapshot['queries']['shopify']['rows']
    prose('product-review:summary')
    paragraph('Historical ROAS comparison','Heading 1');prose('product-review:exclusion-roas')
    table(['Scenario','Ad spend','Attributed revenue','ROAS'],[(r['scenario'],money(r['spend']),money(r['value']),f"{r['roas']:.2f}×") for r in snapshot['queries']['exclusionRoas']['rows']],[2.65,1.15,1.55,1.05])
    prose('product-review:shopify-summary')
    paragraph('Shopify purchases for the 17 reviewed products','Heading 1')
    paragraph('September 4–December 2, 2026, UTC. Merchandise revenue after discounts and refunds; shipping and tax excluded. Purchases include all channels and are not Pinterest-attributed ROAS. Product names are clickable.')
    table(['Product','Pinterest spend','Full orders','Full revenue','Sample orders','Sample revenue'],[((f"#{r['rank']} {r['product']}",r['url']),money(r['spend']),r['fullOrders'],money(r['fullRevenue']),r['sampleOrders'],money(r['sampleRevenue'])) for r in shopify],[2.5,.95,.6,1,.6,.85])
    paragraph('All channel Shopify revenue relative to spend','Heading 1')
    paragraph('Full-product plus sample merchandise revenue during the review window and observed follow-up, divided by Pinterest spend. This is a generous demand screen, not Pinterest-attributed ROAS.')
    table(['Product rank','Combined Shopify revenue','Revenue divided by ad spend'],[(r['rank'],money(r['totalRevenue']),f"{r['revenueToCost']:.2f}×") for r in shopify],[1,2.7,2.7])
    paragraph('Earlier purchases and sample to purchase history','Heading 1')
    paragraph('January 1–December 3 morning backup, 2026, UTC. Six products had full-product sales year to date; 11 had none. Earlier sales are context, not credited against this period’s ads. No matched purchases occurred after December 2 through the morning backup. Only Lampas had an observed same-customer, same-product sample-to-later-purchase sequence: 16 days. This is not causal attribution.')
    table(['Product rank','YTD full revenue','YTD samples','Latest full purchase','Later revenue','Sample to purchase orders'],[(r['rank'],money(r['ytdFullRevenue']),money(r['ytdSampleRevenue']),r['latestFull'],money(r['laterRevenue']),r['sequences']) for r in shopify],[.7,1.15,1.05,1.65,1,.85])
    paragraph('All 23 catalog products ranked by spend','Heading 1')
    paragraph('Original $100-plus catalog cohort, including six higher-return items for comparison. Spend and attributed checkout value cover both catalog ad groups. Other experimental campaigns are excluded from this product table, but included in the account ROAS comparison.')
    table(['Product','Ad spend','Outbound clicks','Purchases','Attributed value','ROAS'],[((f"#{r['rank']} {r['product']}",r['url']),money(r['spend']),r['outboundClicks'],r['checkouts'],money(r['value']),f"{r['roas']:.2f}×") for r in products],[2.3,.9,.75,.7,1.05,.7])
    paragraph('Impressions Pin clicks and Pinterest item identifiers','Heading 1')
    table(['Product rank','Pinterest item ID','Impressions','Pin clicks'],[(r['rank'],r['itemId'],f"{r['impressions']:,}",r['pinClicks']) for r in products],[1,2.4,1.6,1.4])
    paragraph('Earlier prospecting results','Heading 1')
    paragraph('September 4–November 2, prospecting only. These are not directly comparable with combined ad-group totals or a mature ad-click cohort. n.a. means absent from the earlier top-100 capture, not zero.')
    table(['Product rank','Earlier spend','Earlier purchases','Earlier value','Earlier ROAS'],[(r['rank'],money(r['earlierSpend']),r['earlierCheckouts'] if r['earlierCheckouts'] is not None else 'n.a.',money(r['earlierValue']),f"{r['earlierValue']/r['earlierSpend']:.2f}×" if r['earlierSpend'] else 'n.a.') for r in products],[.8,1.35,1.35,1.5,1.4])
    prose('product-review:notes')
    paragraph('Sources and follow up','Heading 1')
    paragraph('Pinterest Campaign Manager product tables captured December 3, 2026; 30-day click and view attribution, conversion-event dates, UTC. Account ROAS uses the retained campaign-day export with 30-day engagement as well. Incomplete API item metrics were not used. Product flags compare attributed value with ad cost, not margin.')
    paragraph('Shopify evidence comes from verified Pine catalog and commerce backups on December 3. Test, cancelled and unpaid orders are excluded. Seven custom sample lines could not be mapped reliably. The extra observation period after December 2 is less than one day, not a completed two-month long tail.')
    paragraph('Fifteen reviewed products were unpublished only from Shopify’s Pinterest channel. Lampas and Fasianella remain published. Google, the Online Store and budgets were unchanged. A read-only follow-up of the two retained products is scheduled for January 2, 2027.')
    path=OUT/'pinterest-review-google-doc.docx';doc.save(path);print(path)

if __name__=='__main__':main()
