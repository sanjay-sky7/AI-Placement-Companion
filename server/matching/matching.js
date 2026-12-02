"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.weights = void 0;
exports.years = years;
exports.parseResume = parseResume;
exports.parseJob = parseJob;
exports.match = match;
const skills_1 = require("./skills");
exports.weights = { skills: .60, experience: .25, requirements: .15 };
function years(text) { const a = [...text.matchAll(/\b(\d+(?:\.\d+)?)\s*(?:\+\s*)?(?:years?|yrs?)\b/gi)].map(m => Number(m[1])); return a.length ? Math.max(...a) : null; }
function parseResume(text) { const sections = {}; let current = 'summary'; for (const line of text.split(/\r?\n/)) {
    const l = line.trim();
    if (!l)
        continue;
    const h = l.replace(/[:\s]+$/, '').toLowerCase();
    const map = { 'skills': 'skills', 'technical skills': 'skills', 'experience': 'experience', 'work experience': 'experience', 'professional experience': 'experience', 'projects': 'projects', 'personal projects': 'projects', 'education': 'education', 'certifications': 'certifications', 'summary': 'summary', 'profile': 'summary', 'objective': 'summary', 'achievements': 'achievements' };
    if (map[h]) {
        current = map[h];
        continue;
    }
    sections[current] = (sections[current] ? sections[current] + '\n' : '') + l;
} return { skills: (0, skills_1.extractSkills)(text), years: years(text), sections }; }
function parseJob(text) { let mode = 'required'; const required = new Set(), preferred = new Set(); const requirements = []; const requiredLines = []; for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line)
        continue;
    if (/^(preferred|nice to have|bonus|desirable|optional)(?:\b|:)/i.test(line))
        mode = 'preferred';
    else if (/^(requirements|required|minimum|essential|qualifications|responsibilities|what you will do)(?:\b|:)/i.test(line))
        mode = 'required';
    const isPreferred = /\b(preferred|nice to have|bonus|desirable|optional|a plus)\b/i.test(line) || mode === 'preferred';
    if (!isPreferred)
        requiredLines.push(line);
    for (const s of (0, skills_1.extractSkills)(line))
        (isPreferred ? preferred : required).add(s);
    if (!isPreferred && (/^[•*\-]\s+/.test(line) || /\b(must|required|responsible|ability|degree|experience|proficient|develop|design|build|manage|collaborate|knowledge)\b/i.test(line)) && line.length > 18)
        requirements.push(line.replace(/^[•*\-]\s+/, ''));
} for (const s of required)
    preferred.delete(s); const requiredText = requiredLines.join('\n'); return { required: [...required], preferred: [...preferred], years: years(requiredText), requirements: [...new Set(requirements)].slice(0, 20) }; }
const stop = new Set('a an the and or of to in for on with as at by is are be have has must required requirements experience years year ability strong good knowledge skills working work using including preferred will can you your we our role develop development'.split(' '));
function tokens(t) { return [...new Set(t.toLowerCase().match(/[a-z][a-z0-9+#.]{2,}/g) || [])].filter(x => !stop.has(x)); }
function match(resumeText, jobText) { const r = parseResume(resumeText), j = parseJob(jobText), known = new Set(r.skills); const all = [...j.required, ...j.preferred]; const matched = all.filter(s => known.has(s)); const missingRequired = j.required.filter(s => !known.has(s)), missingPreferred = j.preferred.filter(s => !known.has(s)); const denom = j.required.length * 2 + j.preferred.length; const skills = denom ? (j.required.filter(s => known.has(s)).length * 2 + j.preferred.filter(s => known.has(s)).length) / denom : null; const experience = j.years !== null && j.years > 0 ? (r.years === null ? 0 : Math.min(1, r.years / j.years)) : null; const rt = new Set(tokens(resumeText)); const details = j.requirements.map(text => { const js = (0, skills_1.extractSkills)(text), ts = tokens(text); let ratio = ts.length ? ts.filter(t => rt.has(t)).length / ts.length : 0; if (js.length)
    ratio = (ratio + js.filter(s => known.has(s)).length / js.length) / 2; const n = years(text); if (n !== null && n > 0)
    ratio = Math.min(ratio, r.years === null ? 0 : r.years / n); return { text, status: ratio >= .75 ? 'matched' : ratio >= .25 ? 'partial' : 'missing', coverage: Math.round(ratio * 100) }; }); const requirements = details.length ? details.reduce((s, x) => s + x.coverage / 100, 0) / details.length : null; const parts = { skills, experience, requirements }; const active = Object.entries(parts).filter(([, v]) => v !== null); const w = active.reduce((s, [k]) => s + exports.weights[k], 0); const score = w ? Math.round(active.reduce((s, [k, v]) => s + v * exports.weights[k], 0) / w * 100) : null; return { score, parts: Object.fromEntries(Object.entries(parts).map(([k, v]) => [k, v === null ? null : Math.round(v * 100)])), matched, missingRequired, missingPreferred, priorities: [...missingRequired, ...missingPreferred].slice(0, 8), requirements: details, resume: r, job: j, method: 'alignment-v1', notes: ['Unvalidated heuristic, not an ATS score or hiring prediction.', 'Unavailable components are excluded and remaining weights are proportionally normalized.', 'An unstated resume experience value is treated as no evidence, not as verified zero years.', 'Requirement coverage is a lexical heuristic; review manually.'] }; }
