import re
from pathlib import Path

HTML = Path(__file__).parents[1] / "stripmap.html"
SOURCE = HTML.read_text(encoding="utf-8")


def test_pdf_pages_split_at_25km_and_continue_to_route_end():
    assert "function makePdfPages" in SOURCE
    assert "for(let start=0;start<totalM;start+=25000)" in SOURCE
    assert "pageRanges.push([start,Math.min(start+25000,totalM)])" in SOURCE
    assert "const pageCount=pageRanges.length" in SOURCE
    assert "Halaman ${pageIndex+1} / ${pageCount} | STA ${fmtSta(pageStart)} - ${fmtSta(pageEnd)}" in SOURCE
    assert "const clipStart=Math.max(start,pageStart),clipEnd=Math.min(end,pageEnd)" in SOURCE
    assert "function downloadPdf(){const pdf=makePdfPages()" in SOURCE


def test_each_pdf_page_has_distinct_page_and_content_objects():
    assert "const pageObject=4+i*2,contentObject=pageObject+1" in SOURCE
    assert "objects[1]=`<< /Type /Pages /Kids [${kids.join(' ')}] /Count ${pageCount} >>`" in SOURCE
    assert "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}]" in SOURCE
