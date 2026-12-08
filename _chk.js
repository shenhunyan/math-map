function L2(a,b){return a;}
function buildT12() {
  var COLS = [['语言','Language'], ['逻辑','Logic'], ['判定','Decidability'], ['结构','Structure']];
  var ROWS = [
    ['停机问题','Halting problem', [2,0,2,0]],
    ['Gödel 第一不完备','Gödel I', [0,2,1,0]],
    ['Con(T) 不可自证','Con(T) not provable', [0,2,0,0]],
    ['Tarski 真不可定义','Tarski undefinability', [0,2,0,0]],
    ['连续统假设','Continuum hypothesis', [0,1,1,0]],
    ['Chomsky 层级','Chomsky hierarchy', [2,0,1,0]],
    ['DLR 可构造性','DLR constructibility', [0,0,0,2]]
  ];
  var MARK = ['·','○','●'];
  var CLS  = ['none','half','full'];
  var h = '<div class="nsec" style="padding:0 0 40px">';
  h += '<div class="hd" style="font-size:13px;color:#1c1b19;font-weight:600;margin-bottom:6px">'
     + L2('表 12 · 问题定位　把问题放回它该在的那一条边界上',
          'Table 12 · where each problem sits') + '</div>';
  h += '<div style="font-size:12px;color:#6a6155;line-height:1.8;max-width:790px">'
     + L2('表 11 说边界有四种。这一张把具体问题一个一个放进去，看它落在哪一条——'
          + '重点是<b>同一个旧问题常常横跨两列</b>，而那两列说的不是同一件事：'
          + '停机问题在语言与判定两列都命中，Gödel 在逻辑列命中、在判定列只是沾边（对 Q 的扩张不可判定，但机制不同源）。',
          'Table 11 says there are four kinds of wall. This places each problem against them. The point is that <b>one problem often touches two columns</b> without the two meaning the same thing: halting hits both language and decidability; Gödel hits logic outright but only grazes decidability, since extensions of Q are undecidable for a different reason.') + '</div>';
  h += '<div class="t12g"><div class="h">' + L2('问题 ＼ 边界','problem ＼ boundary') + '</div>';
  COLS.forEach(function (c) { h += '<div class="h">' + L2(c[0], c[1]) + '</div>'; });
  ROWS.forEach(function (r) {
    h += '<div class="q">' + L2(r[0], r[1]) + '</div>';
    r[2].forEach(function (v) {
      h += '<div class="m ' + CLS[v] + '">' + MARK[v] + '</div>';
    });
  });
  h += '</div>';
  h += '<div class="t12leg">'
     + '<span><i class="full" style="color:#b3541e">●</i>' + L2('命中并越界','hits and crosses') + '</span>'
     + '<span><i class="half" style="color:#2b4f81">○</i>' + L2('命中，但机制不同源','touches, different mechanism') + '</span>'
     + '<span><i class="none">·</i>' + L2('不涉及','not involved') + '</span></div>';
  h += '<div class="t7note">'
     + L2('<b>两处要专门说明</b><br>① <b>DLR 那一行四个点只有一个</b>——这不是漏填，是结论：这套规则只谈「能不能造出来」，造出来之后的语言、逻辑、判定问题它一概不答。<br>② <b>NP 完全不在这张表里</b>。它不是边界，是同一层内部的代价差异，归表 10（资源与迭代）。把它放在这里，会让人以为 P≠NP 与停机问题同源。<br>③ 连续统假设那行两个○，反映了一个悬而未决的归类：书里把它放判定层（靠「逐一标出子集」这个动作失败），但从机制看它靠力迫法造模型，更接近「真 vs 可证」。<b>两处不一致，选一个即可，本表暂用逻辑层。</b>',
          '<b>Two notes</b><br>① <b>The DLR row has a single mark</b> — not an omission but the result: these rules speak only of what can be built, and say nothing about the language, logic or decidability of what comes out.<br>② <b>NP-completeness is absent</b> on purpose. It is not a wall but a cost difference inside one layer, and belongs to table 10. Putting it here would suggest P versus NP shares a mechanism with halting.<br>③ The continuum hypothesis carries two hollow marks because its placement is genuinely unsettled: the book files it under decidability, while the mechanism — forcing a model — is closer to true-versus-provable. One choice is needed; this table uses logic.')
     + '</div></div>';
  t12El.innerHTML = h;
}
buildT12();