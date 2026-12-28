from pathlib import Path
import unittest

HTML = Path(__file__).parents[1] / "stripmap.html"
SOURCE = HTML.read_text(encoding="utf-8")


class StripmapPdfPaginationTests(unittest.TestCase):
    def test_pdf_pages_split_at_20km_and_continue_to_route_end(self):
        self.assertIn("function makePdfPages", SOURCE)
        self.assertIn("for(let start=0;start<totalM;start+=20000)", SOURCE)
        self.assertIn("pageRanges.push([start,Math.min(start+20000,totalM)])", SOURCE)
        self.assertIn("const pageCount=pageRanges.length", SOURCE)
        self.assertIn("Halaman ${pageIndex+1} / ${pageCount} | STA ${fmtSta(pageStart)} - ${fmtSta(pageEnd)}", SOURCE)
        self.assertIn("end=Number(x.to)*10,clipStart=Math.max(start,pageStart),clipEnd=Math.min(end,pageEnd)", SOURCE)
        self.assertIn("function downloadPdf(){const pdf=makePdfPages()", SOURCE)

    def test_screen_and_pdf_stripmaps_draw_dashed_100m_boundaries(self):
        self.assertIn(".track::after", SOURCE)
        self.assertIn("var(--station-step)", SOURCE)
        self.assertIn("--station-step:${1000/maxSta}%", SOURCE)
        self.assertIn("window.STRIPMAP_PDF.hundredMeterSeparators", SOURCE)

    def test_pdf_shows_direct_video_urls_side_by_side_and_legend_below_lanes(self):
        self.assertIn("label:`${lane}: ${item.url}`", SOURCE)
        self.assertIn("addVideoLinks(480)", SOURCE)
        self.assertIn("fontSize=Math.min(7", SOURCE)
        self.assertIn("linkAnns.push(window.STRIPMAP_PDF.linkAnnotation", SOURCE)
        self.assertIn("x0=76,trackW=W-104", SOURCE)
        self.assertIn("text(40,y+3,11,lane)", SOURCE)
        self.assertIn("rect(lx,185,11,9,c)", SOURCE)
        self.assertIn("text(40,155,9,`${rows.length} catatan segmen IRI | STA akhir ${fmtSta(totalM)}`", SOURCE)
        self.assertNotIn("Sumber: Stripmap 2026 master 211226.xlsx", SOURCE)

    def test_each_pdf_page_has_distinct_page_and_content_objects(self):
        self.assertIn("const pageObject=4+i*2,contentObject=pageObject+1", SOURCE)
        self.assertIn("objects[1]=`<< /Type /Pages /Kids [${kids.join(' ')}] /Count ${pageCount} >>`", SOURCE)
        self.assertIn("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${W} ${H}]", SOURCE)


if __name__ == "__main__":
    unittest.main()
