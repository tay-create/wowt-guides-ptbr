/* dc-lite: renders the raid sheets board's template with React.
   The template is a JSON tree made at build time: a node is a string (text) or [tag, attrs, children].
   Holes are {{name}} or {{a.b}}; <sc-if value> shows its children when the value is truthy;
   <sc-for list as> repeats its children once per item, with the item in scope under the "as" name.
   The board's logic is a class with renderVals(); DCLogic gives it React's state, setState and lifecycle. */
(function () {
  'use strict';
  var R = window.React, h = R.createElement;
  var HOLE = /\{\{\s*([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*)\s*\}\}/g;
  var ONE = /^\{\{\s*([A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*)\s*\}\}$/;
  var RENAME = { 'class': 'className', 'for': 'htmlFor', tabindex: 'tabIndex', maxlength: 'maxLength', readonly: 'readOnly',
    autocomplete: 'autoComplete', spellcheck: 'spellCheck', colspan: 'colSpan', rowspan: 'rowSpan', autofocus: 'autoFocus',
    contenteditable: 'contentEditable', crossorigin: 'crossOrigin', srcset: 'srcSet', enterkeyhint: 'enterKeyHint', inputmode: 'inputMode' };

  function lookup(scope, path) {
    if (path === 'true') return true;
    if (path === 'false') return false;
    if (path === 'null') return null;
    var parts = path.split('.'), v, found = false;
    for (var i = scope.length - 1; i >= 0; i--) {
      var s = scope[i];
      if (s && Object.prototype.hasOwnProperty.call(s, parts[0])) { v = s[parts[0]]; found = true; break; }
    }
    if (!found) return undefined;
    for (var k = 1; k < parts.length; k++) v = v == null ? undefined : v[parts[k]];
    return v;
  }
  function str(v) { return v == null || v === false ? '' : String(v); }
  function fill(text, scope) { return text.indexOf('{{') < 0 ? text : text.replace(HOLE, function (_, p) { return str(lookup(scope, p)); }); }
  function attrValue(raw, scope) { var m = ONE.exec(raw); return m ? lookup(scope, m[1]) : fill(raw, scope); }
  function camel(n) { return n.replace(/-([a-z])/g, function (_, c) { return c.toUpperCase(); }); }
  var styleCache = new Map();
  function styleObj(css) {
    var hit = styleCache.get(css);
    if (hit) return hit;
    var o = {};
    css.split(';').forEach(function (decl) {
      var i = decl.indexOf(':');
      if (i < 0) return;
      var k = decl.slice(0, i).trim(), v = decl.slice(i + 1).trim();
      if (!k || !v) return;
      if (k.slice(0, 2) !== '--') k = k.charAt(0) === '-' ? camel(k.slice(1)).replace(/^./, function (c) { return c.toUpperCase(); }) : camel(k);
      o[k] = v;
    });
    if (styleCache.size > 5000) styleCache.clear();
    styleCache.set(css, o);
    return o;
  }
  function propName(n) {
    if (RENAME[n]) return RENAME[n];
    if (n.slice(0, 5) === 'aria-' || n.slice(0, 5) === 'data-') return n;
    return n.indexOf('-') > 0 ? camel(n) : n;
  }
  function render(node, scope, key) {
    if (typeof node === 'string') return node.indexOf('{{') < 0 ? node : fill(node, scope);
    var tag = node[0], attrs = node[1], kids = node[2];
    if (tag === 'sc-if') return lookup(scope, ONE.exec(attrs.value)[1]) ? h(R.Fragment, { key: key }, renderKids(kids, scope)) : null;
    if (tag === 'sc-for') {
      var list = lookup(scope, ONE.exec(attrs.list)[1]), as = attrs.as;
      if (!list || !list.length) return null;
      var out = new Array(list.length);
      for (var i = 0; i < list.length; i++) { var s = {}; s[as] = list[i]; out[i] = h(R.Fragment, { key: i }, renderKids(kids, scope.concat([s]))); }
      return h(R.Fragment, { key: key }, out);
    }
    var props = { key: key };
    for (var n in attrs) {
      if (n.slice(0, 17) === 'hint-placeholder-') continue;
      var v = attrValue(attrs[n], scope);
      if (n === 'style') { props.style = typeof v === 'string' ? styleObj(v) : v; continue; }
      if (v === undefined || v === null || v === false && n.slice(0, 5) !== 'aria-') continue;
      props[propName(n)] = v;
    }
    return kids.length ? h(tag, props, renderKids(kids, scope)) : h(tag, props);
  }
  function renderKids(kids, scope) {
    if (kids.length === 1) return render(kids[0], scope, 0);
    var out = new Array(kids.length);
    for (var i = 0; i < kids.length; i++) out[i] = render(kids[i], scope, i);
    return out;
  }

  class DCLogic extends R.Component {
    render() { return render(window.DC_TEMPLATE, [this.renderVals()], 0); }
  }
  window.DCLogic = DCLogic;
  window.dcRender = render;
})();
