// Benign script fixture: contains the generic script-engine strings that used
// to match the AsyncRAT loader rule (and matched 30 real files under
// C:\Program Files). It must never match the shipped rule again.
var sh = new ActiveXObject("WScript.Shell");
var encoded = String.fromCharCode(65, 66, 67);
eval(encoded);
