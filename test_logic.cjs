const fs=require('node:fs'), assert=require('node:assert/strict')
const nodes={}
global.document={getElementById:id=>nodes[id]??={value:'',showModal(){this.open=true},close(){this.open=false}}}
const source=fs.readFileSync(__dirname+'/RevenueGuard.html','utf8').split('<script>')[1].split('</script>')[0]
eval(source+`
assert.equal(data.length,7)
assert.equal(calc(data[0]).unbilled,2500000)
assert.equal(calc(data[0]).open,500000)
assert.equal(calc(data[5]).credit,100000)
assert.equal(calc(data[5]).over,100000)
assert.throws(()=>validate([sample[0],sample[0]]))
assert.throws(()=>validate([{...sample[0],usage:-1}]))
for(const x of data){
 const t=calc(x)
 assert.equal(t.expected,t.applied+t.due+t.unbilled)
}
review(0)
for(const k in fields)$(k).valueAsNumber=data[0][k]
$('usage').valueAsNumber=1600000
$('detail').oninput()
$('edit').onclick()
assert.equal(calc(data[0]).expected,8000000)
$('approve').onclick()
assert.equal(status(data[0]),'Approved')
replace(JSON.parse(fs.readFileSync(__dirname+'/example.json')),'Imported')
assert.equal(calc(data[1]).paid,3800000)
assert.equal(status(data[1]),'Matched')
assert.match(draft(data[0]),/flagged/)
console.log('Logic tests passed')
`)
