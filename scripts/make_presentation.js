const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");
const { applyTheme } = require("/mnt/skills/public/pptx/scripts/apply_theme.js");

const THEME = {
  name: "OpsMind", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1:"0B1B2B", lt1:"FFFFFF", dk2:"334155", lt2:"E6F4F1",
    accent1:"14B8A6", accent2:"F59E0B", accent3:"7C3AED", accent4:"2563EB", accent5:"E11D48", accent6:"64748B",
    hlink:"2563EB", folHlink:"7C3AED" }
};
const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "OpsMind - Operational Intelligence Platform";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

async function icon(Comp, color) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color:"#"+color, size:"256" }));
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// ---- layouts
pres.defineSlideMaster({ title:"TITLE_DARK", background:{ color: C.text1 }, objects:[
  { placeholder:{ options:{ name:"title", type:"title", x:0.7, y:1.6, w:8.6, h:1.3, fontSize:44, bold:true, color:C.background1, fontFace:"Cambria", valign:"top", align:"left", margin:0 }, text:"" } },
  { placeholder:{ options:{ name:"body", type:"body", x:0.7, y:3.05, w:8.0, h:1.0, fontSize:18, color:C.background2, valign:"top", align:"left", margin:0 }, text:"" } },
]});
pres.defineSlideMaster({ title:"CONTENT", background:{ color: C.background1 }, slideNumber:{ x:9.2, y:5.25, fontSize:10, color:C.accent6 }, objects:[
  { placeholder:{ options:{ name:"title", type:"title", x:0.5, y:0.3, w:9.0, h:0.8, fontSize:34, bold:true, color:C.text1, fontFace:"Cambria", valign:"middle", align:"left", margin:0 }, text:"" } },
  { text:{ text:"OpsMind", options:{ x:0.5, y:5.2, w:2, h:0.3, fontSize:10, color:C.accent6, margin:0 } } },
]});
pres.defineSlideMaster({ title:"CLOSING_DARK", background:{ color: C.text1 }, objects:[
  { placeholder:{ options:{ name:"title", type:"title", x:0.5, y:0.3, w:9.0, h:0.8, fontSize:34, bold:true, color:C.background1, fontFace:"Cambria", valign:"middle", align:"left", margin:0 }, text:"" } },
]});

const shadow = () => ({ type:"outer", color:"000000", blur:8, offset:2, angle:90, opacity:0.12 });
const card = (s, x, y, w, h, name, fill=C.background2) =>
  s.addShape(pres.ShapeType.roundRect, { x, y, w, h, rectRadius:0.12, fill:{ color:fill }, shadow:shadow(), objectName:name });

(async () => {
  const ic = {
    chart: await icon(fa.FaChartLine, "FFFFFF"), net: await icon(fa.FaProjectDiagram, "FFFFFF"),
    brain: await icon(fa.FaBrain, "FFFFFF"), robot: await icon(fa.FaRobot, "FFFFFF"),
    db: await icon(fa.FaDatabase, "FFFFFF"), py: await icon(fa.FaPython, "FFFFFF"),
    srv: await icon(fa.FaServer, "FFFFFF"), win: await icon(fa.FaDesktop, "FFFFFF"), cloud: await icon(fa.FaCloud, "FFFFFF"),
    cog: await icon(fa.FaCogs, "FFFFFF"),
  };

  // 1 Title
  pres.addSection({ title:"Intro" });
  let s = pres.addSlide({ masterName:"TITLE_DARK", sectionTitle:"Intro" });
  s.addText("OpsMind", { placeholder:"title" });
  s.addText("Operational intelligence powered by data science, deep learning and an autonomous reasoning agent", { placeholder:"body" });
  [["accent1",0],["accent4",1],["accent3",2],["accent5",3]].forEach(([c,i]) =>
    s.addShape(pres.ShapeType.ellipse, { x:6.6+i*0.7, y:0.8+(i%2)*0.5, w:0.5, h:0.5, fill:{ color:C[c] }, objectName:"Motif dot "+(i+1) }));
  s.addNotes("OpsMind watches a production system, detects problems with two independent models, explains the likely cause and can fix it automatically.");

  // 2 What it does
  pres.addSection({ title:"Overview" });
  s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Overview" });
  s.addText("What OpsMind does", { placeholder:"title" });
  const stats = [["4","live metrics watched every second",C.accent1],["2","independent detectors that must agree",C.accent4],["4","incident types diagnosed and fixed",C.accent5]];
  stats.forEach(([n,l,col],i) => {
    const x = 0.5 + i*3.05;
    card(s, x, 1.4, 2.85, 2.2, "Stat card "+(i+1));
    s.addText(n, { x:x+0.2, y:1.55, w:2.45, h:1.1, fontSize:64, bold:true, color:col, fontFace:"Cambria", margin:0, isTextBox:true });
    s.addText(l, { x:x+0.2, y:2.7, w:2.45, h:0.75, fontSize:16, color:C.text2, margin:0, valign:"top", isTextBox:true });
  });
  s.addText("Problem: operations teams drown in dashboards and alerts and still diagnose incidents by hand.", { x:0.5, y:3.95, w:9.0, h:0.45, fontSize:16, color:C.text1, margin:0, isTextBox:true });
  s.addText("Idea: detect early, explain the cause with confidence, recommend (or run) the fix, and learn when the system recovers.", { x:0.5, y:4.4, w:9.0, h:0.6, fontSize:16, color:C.text1, margin:0, valign:"top", isTextBox:true });
  s.addNotes("Four metrics, two detectors, four incident types.");

  // 3 Layers
  s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Overview" });
  s.addText("Four intelligence layers", { placeholder:"title" });
  const layers = [
    ["Operational intelligence","Live telemetry, KPIs, incident timeline",ic.chart,"accent1"],
    ["Data science","Z-scores, IsolationForest, trend forecast",ic.net,"accent4"],
    ["Deep learning","PyTorch autoencoder on sliding windows",ic.brain,"accent3"],
    ["Reasoning agent","Diagnose, plan, explain, act",ic.robot,"accent5"],
  ];
  layers.forEach(([t,d,img,col],i) => {
    const x = 0.5 + (i%2)*4.6, y = 1.35 + Math.floor(i/2)*1.85;
    card(s, x, y, 4.4, 1.65, "Layer card "+(i+1));
    s.addShape(pres.ShapeType.ellipse, { x:x+0.25, y:y+0.45, w:0.75, h:0.75, fill:{ color:C[col] }, objectName:"Icon circle "+(i+1) });
    s.addImage({ data:img, x:x+0.42, y:y+0.62, w:0.41, h:0.41, altText:t+" icon" });
    s.addText(t, { x:x+1.2, y:y+0.3, w:3.05, h:0.4, fontSize:20, bold:true, color:C.text1, margin:0, isTextBox:true });
    s.addText(d, { x:x+1.2, y:y+0.75, w:3.05, h:0.7, fontSize:14, color:C.text2, margin:0, valign:"top", isTextBox:true });
  });

  // 4 Workflow image
  pres.addSection({ title:"Design" });
  s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Design" });
  s.addText("Workflow", { placeholder:"title" });
  const wf = await sharp("../images/workflow.png").metadata();
  let w = 8.6, h = w*wf.height/wf.width; if (h>3.95){ h=3.95; w=h*wf.width/wf.height; }
  s.addImage({ path:"../images/workflow.png", x:(10-w)/2, y:1.2, w, h, altText:"Workflow: telemetry, feature prep, three analysis models, anomaly fusion, reasoning agent, remediation and dashboard, with a feedback loop" });
  s.addNotes("Left to right: collect, prepare, detect and predict, reason and act. The dashed line is the feedback loop.");

  // 5 Mind map image
  s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Design" });
  s.addText("Mind map", { placeholder:"title" });
  const mm = await sharp("../images/mindmap.png").metadata();
  w = 8.6; h = w*mm.height/mm.width; if (h>3.95){ h=3.95; w=h*mm.width/mm.height; }
  s.addImage({ path:"../images/mindmap.png", x:(10-w)/2, y:1.2, w, h, altText:"Mind map of OpsMind with branches: operational intelligence, data science, deep learning, reasoning agent and platform" });

  // 6 Data
  pres.addSection({ title:"Data and platform" });
  s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Data and platform" });
  s.addText("Data used", { placeholder:"title" });
  const hdr = (t) => ({ text:t, options:{ bold:true, color:C.background1, fill:{ color:C.text1 }, fontSize:13 } });
  const cell = (t, o={}) => ({ text:t, options:{ fontSize:13, color:C.text1, ...o } });
  s.addTable([
    [hdr("Metric"), hdr("Unit"), hdr("Normal behaviour"), hdr("Under incident")],
    [cell("cpu",{bold:true}), cell("%"), cell("about 45, daily wave + noise"), cell("+40 saturation, +25 surge")],
    [cell("latency",{bold:true}), cell("ms"), cell("about 120, follows CPU"), cell("+350 slow database")],
    [cell("errors",{bold:true}), cell("%"), cell("about 0.8"), cell("+9 dependency failure")],
    [cell("throughput",{bold:true}), cell("req/s"), cell("about 1000, daily wave"), cell("x2.1 surge, x0.55 failure")],
  ], { x:0.5, y:1.3, w:9.0, colW:[1.5,0.9,3.3,3.3], rowH:0.42, border:{ type:"solid", pt:0.5, color:"CBD5E1" }, fill:{ color:C.background1 }, valign:"middle", autoPage:false });
  [["Simulated","all data is generated by a built-in telemetry simulator",C.accent2],["700 ticks","warm-up window used to train the models",C.accent1],["750 rows","sample_telemetry.csv with labelled incidents",C.accent4]].forEach(([n,l,col],i) => {
    const x = 0.5 + i*3.05;
    card(s, x, 3.65, 2.85, 1.25, "Data callout "+(i+1));
    s.addText(n, { x:x+0.2, y:3.72, w:2.45, h:0.55, fontSize:26, bold:true, color:col, fontFace:"Cambria", margin:0, isTextBox:true });
    s.addText(l, { x:x+0.2, y:4.28, w:2.45, h:0.55, fontSize:13, color:C.text2, margin:0, valign:"top", isTextBox:true });
  });
  s.addNotes("The data is synthetic. To use real data, replace Telemetry.tick() with a metrics source such as Prometheus or CloudWatch.");

  // 7 Platform
  s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Data and platform" });
  s.addText("Platform and tech stack", { placeholder:"title" });
  const stack = [
    ["Python 3","language and background thread",ic.py,"accent4"],
    ["Flask 3","web server and REST API",ic.srv,"accent1"],
    ["scikit-learn + NumPy","IsolationForest, statistics",ic.cog,"accent2"],
    ["PyTorch","autoencoder (CPU is enough)",ic.brain,"accent3"],
    ["Chart.js (browser)","live charts and dashboard",ic.win,"accent6"],
    ["Claude API (optional)","natural-language answers",ic.cloud,"accent5"],
  ];
  stack.forEach(([t,d,img,col],i) => {
    const x = 0.5 + (i%3)*3.05, y = 1.3 + Math.floor(i/3)*1.75;
    card(s, x, y, 2.85, 1.55, "Stack card "+(i+1));
    s.addShape(pres.ShapeType.ellipse, { x:x+0.2, y:y+0.2, w:0.6, h:0.6, fill:{ color:C[col] }, objectName:"Stack icon circle "+(i+1) });
    s.addImage({ data:img, x:x+0.34, y:y+0.34, w:0.32, h:0.32, altText:t+" icon" });
    s.addText(t, { x:x+0.2, y:y+0.88, w:2.5, h:0.3, fontSize:16, bold:true, color:C.text1, margin:0, isTextBox:true });
    s.addText(d, { x:x+0.2, y:y+1.18, w:2.5, h:0.3, fontSize:13, color:C.text2, margin:0, isTextBox:true });
  });
  s.addText("Runs on any laptop or server: python app.py, then open http://localhost:5000", { x:0.5, y:4.85, w:9.0, h:0.3, fontSize:14, color:C.text2, margin:0, isTextBox:true });

  // 8 Models
  pres.addSection({ title:"Intelligence" });
  s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Intelligence" });
  s.addText("Data science and deep learning", { placeholder:"title" });
  [["Data science","accent4",["Z-score baseline learned from 700 normal ticks","IsolationForest: 150 trees, 1% contamination","Forecast: linear fit on last 40 points, 15 s ahead, 95% band"]],
   ["Deep learning","accent3",["Input: 8 ticks x 4 metrics = 32 values","Autoencoder 32-24-6-24-32, Adam, 250 epochs","Alert when reconstruction error beats the training threshold"]]].forEach(([t,col,items],i) => {
    const x = 0.5 + i*4.6;
    card(s, x, 1.35, 4.4, 3.5, "Model card "+(i+1));
    s.addShape(pres.ShapeType.roundRect, { x:x+0.25, y:1.55, w:1.9, h:0.4, rectRadius:0.2, fill:{ color:C[col] }, objectName:"Tag "+(i+1) });
    s.addText(t, { x:x+0.25, y:1.55, w:1.9, h:0.4, fontSize:14, bold:true, color:C.background1, align:"center", valign:"middle", margin:0, isTextBox:true });
    s.addText(items.map((t2,j)=>({ text:t2, options:{ bullet:true, breakLine:j<items.length-1, paraSpaceAfter:10 } })),
      { x:x+0.25, y:2.2, w:3.9, h:2.5, fontSize:15, color:C.text1, valign:"top", margin:0, isTextBox:true });
  });
  s.addNotes("An alert needs both detectors to agree, which cuts false alarms.");

  // 9 Agent table
  s = pres.addSlide({ masterName:"CONTENT", sectionTitle:"Intelligence" });
  s.addText("Reasoning agent in action", { placeholder:"title" });
  s.addTable([
    [hdr("Incident"), hdr("Signal pattern"), hdr("Agent action")],
    [cell("CPU saturation",{bold:true}), cell("CPU and latency up, traffic flat"), cell("Scale out, restart hot workers")],
    [cell("Traffic surge",{bold:true}), cell("Throughput spikes, load follows"), cell("Autoscale, rate-limit clients")],
    [cell("Dependency failure",{bold:true}), cell("Errors up, throughput down"), cell("Circuit breaker, fail over, roll back")],
    [cell("Slow database",{bold:true}), cell("Latency up alone"), cell("Kill slow queries, add replica")],
  ], { x:0.5, y:1.3, w:9.0, colW:[2.3,3.3,3.4], rowH:0.5, border:{ type:"solid", pt:0.5, color:"CBD5E1" }, fill:{ color:C.background1 }, valign:"middle", autoPage:false });
  s.addText("Each diagnosis comes with a ranked list of causes and a confidence score, then the agent clears the incident and logs it to the timeline.", { x:0.5, y:4.2, w:9.0, h:0.7, fontSize:16, color:C.text1, margin:0, valign:"top", isTextBox:true });

  // 10 Limits & next
  pres.addSection({ title:"Wrap-up" });
  s = pres.addSlide({ masterName:"CLOSING_DARK", sectionTitle:"Wrap-up" });
  s.addText("Limits and next steps", { placeholder:"title" });
  [["Honest limits",["Data is simulated, not from a real system","The agent is rule-guided reasoning, not general (strong) AI"],"accent2"],
   ["Next steps",["Connect Prometheus or CloudWatch","LSTM forecasting and scheduled retraining","Human approval step before risky actions"],"accent1"]].forEach(([t,items,col],i) => {
    const x = 0.5 + i*4.6;
    s.addShape(pres.ShapeType.roundRect, { x, y:1.4, w:4.4, h:3.3, rectRadius:0.12, fill:{ color:C.text2 }, objectName:"Closing card "+(i+1) });
    s.addText(t, { x:x+0.3, y:1.6, w:3.8, h:0.5, fontSize:22, bold:true, color:C[col], fontFace:"Cambria", margin:0, isTextBox:true });
    s.addText(items.map((t2,j)=>({ text:t2, options:{ bullet:true, breakLine:j<items.length-1, paraSpaceAfter:10 } })),
      { x:x+0.3, y:2.3, w:3.8, h:2.2, fontSize:16, color:C.background1, valign:"top", margin:0, isTextBox:true });
  });

  await pres.writeFile({ fileName:"../presentation/OpsMind_Presentation.pptx" });
  await applyTheme("../presentation/OpsMind_Presentation.pptx", THEME);
  console.log("done");
})();
