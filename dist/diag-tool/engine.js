// 离线推理引擎：输入症状关键词或自由文本，从知识库返回排序后的根因与处置。
const KBX = (typeof window !== "undefined" && window.KB) ? window.KB : require("./kb.js");

function matchSymptoms(text) {
  const t = (text || "").toLowerCase();
  const hits = [];
  for (const [key, sym] of Object.entries(KBX.symptoms)) {
    let score = 0;
    if (t.includes(key.replace(/_/g, " "))) score += 50;
    for (const kw of sym.keywords) {
      if (t.includes(kw.toLowerCase())) score += 10;
    }
    if (score > 0) hits.push({ key, score });
  }
  hits.sort((a, b) => b.score - a.score);
  return hits;
}

function diagnose(input, opts = {}) {
  const hits = matchSymptoms(input);
  if (hits.length === 0) {
    return { ok: false, message: "未匹配到已知症状。请描述更具体的现象（如：看不了直播 / PoE 不供电 / 夜里集体掉线 / 环路风暴 / 跨VLAN不通）。", hits: [] };
  }
  // 收集命中的原因，按置信度降序
  const causes = [];
  for (const h of hits) {
    const sym = KBX.symptoms[h.key];
    // 主症状(分数最高)的 cause 置信度保留；次要症状按命中强度打折
    const factor = h === hits[0] ? 1 : 0.7;
    for (const c of sym.causes) {
      causes.push({
        symptom: sym.label,
        name: c.name,
        conf: Math.round(c.conf * factor),
        rule: c.rule,
        fix: c.fix,
        ref: c.ref,
      });
    }
  }
  causes.sort((a, b) => b.conf - a.conf);
  return { ok: true, topSymptom: KBX.symptoms[hits[0].key].label, causes: causes.slice(0, opts.max || 5), hits: hits.map(h => KBX.symptoms[h.key].label) };
}

// 供 Node 直接运行做演示
if (typeof require !== "undefined" && require.main === module) {
  const samples = [
    "摄像头在平台显示在线，但点开看不了实时画面",
    "PoE 交换机插上摄像头灯亮但终端不启动",
    "夜里所有摄像头集体掉线，白天正常",
    "交换机接了一根线之后整个网络广播风暴，电脑全红",
    "跨VLAN ping 不通，trunk 也配了",
    "随便写点啥",
  ];
  for (const s of samples) {
    console.log("\n========== 输入: " + s + " ==========");
    const r = diagnose(s);
    if (!r.ok) { console.log("  " + r.message); continue; }
    console.log("  识别症状: " + r.topSymptom + "  (关联: " + r.hits.join("、") + ")");
    r.causes.forEach((c, i) => {
      console.log("  " + (i + 1) + ". [" + c.conf + "%] " + c.name + "  (" + c.ref + ")");
      console.log("     现象: " + c.rule);
      console.log("     处置: " + c.fix);
    });
  }
}

if (typeof module !== "undefined" && module.exports) module.exports = { diagnose, matchSymptoms };
if (typeof window !== "undefined") window.DiagEngine = { diagnose, matchSymptoms };
