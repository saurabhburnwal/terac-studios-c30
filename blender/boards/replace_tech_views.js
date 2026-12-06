var src = new PDFDocument(scriptArgs[0]), overlay = new PDFDocument(scriptArgs[1]);
var p = src.loadPage(0), red = p.createAnnotation("Redact");
red.setRect([430,72,809,457]);red.update();p.applyRedactions(false,1,0,0);
var dest = src.findPage(0), plate = overlay.findPage(0);
var resources = src.graftObject(plate.get('Resources'));
var form = src.addStream(plate.get('Contents').readStream(), {Type:'XObject',Subtype:'Form',BBox:[0,0,841.91998,594.95996],Resources:resources});
var dict=dest.get('Resources').get('XObject');dict.put('CurrentProductViews',form);
var original=dest.get('Contents'), arr=src.newArray();
if(original.isArray()){original.forEach(function(k,v){arr.push(v);});}else{arr.push(original);}
arr.push(src.addStream('q /CurrentProductViews Do Q\n',{}));dest.put('Contents',arr);
src.save(scriptArgs[2],'garbage=4,compress');
