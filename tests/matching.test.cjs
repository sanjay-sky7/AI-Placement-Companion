const test=require('node:test');const assert=require('node:assert/strict');const {match,parseJob,parseResume}=require('../server/matching/matching.js');const {extractSkills}=require('../server/matching/skills.js');
test('aliases and boundaries',()=>{assert.deepEqual(extractSkills('JS, ReactJS and C++'),['JavaScript','C++','React']);assert(!extractSkills('JavaScript and coffee').includes('Java'));});
test('required weight and preferred exclusion',()=>{const r=match('JavaScript','Required: JavaScript\nPreferred: Docker');assert.equal(r.parts.skills,67);assert.deepEqual(r.missingPreferred,['Docker']);});
test('no evidence is null when no criteria',()=>assert.equal(match('nothing here','hello there').score,null));
test('experience largest explicit value, no date math',()=>{assert.equal(parseResume('2019–2024\n2 years\n3 years').years,3);assert.equal(parseResume('2019–2024').years,null);});
test('experience score and priorities',()=>{const r=match('React, 1 year','Required: React, Python\n2 years experience\nPreferred: Docker');assert.equal(r.parts.experience,50);assert.deepEqual(r.priorities,['Python','Docker']);});
test('required overrides preferred',()=>assert.deepEqual(parseJob('Preferred: React\nRequired: React').preferred,[]));
test('preferred experience does not set required years',()=>assert.equal(parseJob('Requirements\n2 years experience\nPreferred\n5 years experience').years,2));
