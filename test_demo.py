"""Run with python test_demo.py using Playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from bridge import merge
import io,json,shutil,tempfile,gzip,subprocess,sys
root=Path(__file__).resolve().parent
with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    b=pw.chromium.launch()
    p=b.new_page()
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('dialog',lambda d:d.accept())
    p.set_default_timeout(3000)
    p.goto((root/'RevenueGuard.html').as_uri())
    assert p.locator('tbody tr').count()==7
    assert p.evaluate("calc(data[0]).unbilled===2500000 && calc(data[0]).open===500000")
    assert p.evaluate("data.every(x=>{const t=calc(x);return t.expected===t.applied+t.due+t.unbilled})")
    assert p.evaluate("calc(data[5]).over===100000 && calc(data[5]).credit===100000")
    with p.expect_download() as dl:p.click('#save')
    sample=json.loads(Path(dl.value.path()).read_text())[:2]
    ledger=Path(tmp)/'contracts.json'
    ledger.write_text(json.dumps(sample,indent=2))
    gz=Path(tmp)/'submission.csv.gz'
    gz.write_bytes(gzip.compress((root/'submission.csv').read_bytes()))
    target=Path(tmp)/'import.json'
    subprocess.run([sys.executable,str(root/'bridge.py'),str(ledger),str(gz),str(target)],check=True)
    p.click('.link >> nth=0')
    p.fill('#usage','1600000')
    assert '₹80,000' in p.inner_text('#math')
    p.click('#edit')
    p.click('#approve')
    p.select_option('#filter',label='Approved')
    assert p.locator('tbody tr[data-id]').count()==1
    with p.expect_download() as dl:p.click('#report')
    assert 'Approved' in Path(dl.value.path()).read_text()
    p.set_input_files('#file',target)
    p.wait_for_selector('text=Imported data')
    assert p.evaluate("data.length===2 && calc(data[1]).paid===3800000 && !data[0].approved")
    p.set_input_files('#file',dict(name='bad.json',mimeType='application/json',buffer=b'[]'))
    p.wait_for_selector('#err:not(:empty)')
    assert p.evaluate('data.length===2')
    p.set_viewport_size(dict(width=390,height=844))
    assert p.evaluate('document.body.scrollWidth<=390')
    assert not errors,errors
    b.close()
print('Passed')
