define("618e472d-872f-4a9c-a1d2-763459c01f82_1.0.1.0", ["@microsoft/sp-core-library","@microsoft/sp-application-base","react-dom","react","@microsoft/sp-loader"], (__WEBPACK_EXTERNAL_MODULE__676__, __WEBPACK_EXTERNAL_MODULE__841__, __WEBPACK_EXTERNAL_MODULE__398__, __WEBPACK_EXTERNAL_MODULE__959__, __WEBPACK_EXTERNAL_MODULE__414__) => { return /******/ (() => { // webpackBootstrap
/******/ 	"use strict";
/******/ 	var __webpack_modules__ = ({

/***/ 624:
/*!**********************************************************!*\
  !*** ./lib/skillFlowNav/components/NavHeader.module.css ***!
  \**********************************************************/
/***/ ((__unused_webpack_module, __webpack_exports__, __webpack_require__) => {

__webpack_require__.r(__webpack_exports__);
/* harmony export */ __webpack_require__.d(__webpack_exports__, {
/* harmony export */   "default": () => (__WEBPACK_DEFAULT_EXPORT__)
/* harmony export */ });
/* harmony import */ var _node_modules_microsoft_sp_css_loader_node_modules_microsoft_load_themed_styles_lib_es6_index_js__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! ../../../node_modules/@microsoft/sp-css-loader/node_modules/@microsoft/load-themed-styles/lib-es6/index.js */ 323);
// Imports


_node_modules_microsoft_sp_css_loader_node_modules_microsoft_load_themed_styles_lib_es6_index_js__WEBPACK_IMPORTED_MODULE_0__.loadStyles(":host ::ng-deep{--navy:#1b2559;--navy2:#232d6b;--gold:#f5a623;--gold2:#e8961a;--gold-light:#fff3dc;--gold-mid:#ffe4a8;--white:#fff;--bg:#f4f7fe;--bg2:#eef2fb;--border:#e0e5f2;--ink:#1b2559;--ink2:#2d3869;--ink3:#707eae;--ink4:#a3aed0;--f:\"Poppins\",sans-serif;--r:10px;--rl:14px;--rxl:18px;--r2xl:24px;--r3xl:30px;--sh:0 1px 4px rgba(27,37,89,.06),0 1px 2px rgba(27,37,89,.04);--shm:0 4px 20px rgba(27,37,89,.1),0 2px 6px rgba(27,37,89,.06);--shl:0 14px 40px rgba(27,37,89,.14),0 4px 12px rgba(27,37,89,.07)}.beTabs_4b8091bf{align-items:center;background:var(--navy);border-bottom:3px solid var(--gold);box-shadow:var(--shm);display:flex;flex-wrap:wrap;font-family:var(--f);gap:3px;padding:8px 18px}.beTabsLogo_4b8091bf{gap:9px;margin-right:18px}.beTabsLogo_4b8091bf,.beeHexSm_4b8091bf{-ms-flex-align:center;-ms-flex-negative:0;align-items:center;display:flex;flex-shrink:0}.beeHexSm_4b8091bf{-ms-flex-pack:center;background:var(--gold);clip-path:polygon(50% 0,95% 25%,95% 75%,50% 100%,5% 75%,5% 25%);color:var(--navy);font-size:12px;font-weight:900;height:28px;justify-content:center;width:28px}.beTabsBrand_4b8091bf{color:#fff;font-size:13px;font-weight:800;letter-spacing:-.2px}.beTabsBrand_4b8091bf b{color:var(--gold)}.beTnb_4b8091bf{align-items:center;background:0 0;border:1px solid transparent;border-radius:6px;color:hsla(0,0%,100%,.45);cursor:pointer;display:inline-flex;font-family:var(--f);font-size:11px;font-weight:600;gap:4px;letter-spacing:.1px;padding:5px 12px;transition:all .14s ease;white-space:nowrap}.beTnb_4b8091bf:hover{background:hsla(0,0%,100%,.08);color:hsla(0,0%,100%,.8)}.beTnb_4b8091bf.on_4b8091bf{background:rgba(245,166,35,.12);border-color:rgba(245,166,35,.22);color:var(--gold)}@keyframes slideDown_4b8091bf{0%{opacity:0;transform:translateY(-8px)}to{opacity:1;transform:translateY(0)}}@keyframes fadeUp_4b8091bf{0%{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}\n/*# sourceMappingURL=data:application/json;base64,eyJ2ZXJzaW9uIjozLCJzb3VyY2VzIjpbImZpbGU6Ly8vQzovVXNlcnMvQVNVUzEvRGVza3RvcC9QRkUvU0tJTExGTE9XX0lBXzIwMjYvbmF2YmFyL3NyYy9za2lsbEZsb3dOYXYvY29tcG9uZW50cy9OYXZIZWFkZXIubW9kdWxlLnNjc3MiXSwibmFtZXMiOltdLCJtYXBwaW5ncyI6IkFBS0EsZ0JBQ0UsY0FBQSxDQUNBLGVBQUEsQ0FDQSxjQUFBLENBQ0EsZUFBQSxDQUNBLG9CQUFBLENBQ0Esa0JBQUEsQ0FDQSxZQUFBLENBQ0EsWUFBQSxDQUNBLGFBQUEsQ0FDQSxnQkFBQSxDQUNBLGFBQUEsQ0FDQSxjQUFBLENBQ0EsY0FBQSxDQUNBLGNBQUEsQ0FDQSx3QkFBQSxDQUNBLFFBQUEsQ0FDQSxTQUFBLENBQ0EsVUFBQSxDQUNBLFdBQUEsQ0FDQSxXQUFBLENBQ0EsOERBQUEsQ0FDQSwrREFBQSxDQUNBLGtFQUFBLENBSUYsaUJBTUUsa0JBQUEsQ0FMQSxzQkFBQSxDQU1BLG1DQUFBLENBRUEscUJBQUEsQ0FOQSxZQUFBLENBRUEsY0FBQSxDQUdBLG9CQUFBLENBSkEsT0FBQSxDQUZBLGdCQU9BLENBR0YscUJBR0UsT0FBQSxDQUNBLGlCQUNBLENBR0Ysd0NBTkUscUJBQUEsQ0FHQSxtQkFBQSxDQUhBLGtCQUFBLENBREEsWUFBQSxDQUlBLGFBY0EsQ0FYRixtQkFPRSxvQkFBQSxDQUpBLHNCQUFBLENBQ0EsK0RBQUEsQ0FNQSxpQkFBQSxDQUZBLGNBQUEsQ0FDQSxlQUFBLENBUEEsV0FBQSxDQUtBLHNCQUFBLENBTkEsVUFVQSxDQUdGLHNCQUdFLFVBQUEsQ0FGQSxjQUFBLENBQ0EsZUFBQSxDQUVBLG9CQUFBLENBRUEsd0JBQ0UsaUJBQUEsQ0FLSixnQkFjRSxrQkFBQSxDQVJBLGNBQUEsQ0FDQSw0QkFBQSxDQUxBLGlCQUFBLENBTUEseUJBQUEsQ0FIQSxjQUFBLENBUUEsbUJBQUEsQ0FKQSxvQkFBQSxDQU5BLGNBQUEsQ0FDQSxlQUFBLENBV0EsT0FBQSxDQUpBLG1CQUFBLENBVkEsZ0JBQUEsQ0FTQSx3QkFBQSxDQUVBLGtCQUdBLENBRUEsc0JBRUUsOEJBQUEsQ0FEQSx3QkFDQSxDQUdGLDRCQUVFLCtCQUFBLENBQ0EsaUNBQUEsQ0FGQSxpQkFFQSxDQUtKLDhCQUNFLEdBQ0UsU0FBQSxDQUNBLDBCQUFBLENBRUYsR0FDRSxTQUFBLENBQ0EsdUJBQUEsQ0FBQSxDQUlKLDJCQUNFLEdBQ0UsU0FBQSxDQUNBLDBCQUFBLENBRUYsR0FDRSxTQUFBLENBQ0EsY0FBQSxDQUFBIiwiZmlsZSI6Ik5hdkhlYWRlci5tb2R1bGUuY3NzIn0= */", true);

// Exports
/* harmony default export */ const __WEBPACK_DEFAULT_EXPORT__ = ({
  beTabs_4b8091bf: "beTabs_4b8091bf",
  beTabsLogo_4b8091bf: "beTabsLogo_4b8091bf",
  beeHexSm_4b8091bf: "beeHexSm_4b8091bf",
  beTabsBrand_4b8091bf: "beTabsBrand_4b8091bf",
  beTnb_4b8091bf: "beTnb_4b8091bf",
  on_4b8091bf: "on_4b8091bf",
  slideDown_4b8091bf: "slideDown_4b8091bf",
  fadeUp_4b8091bf: "fadeUp_4b8091bf"
});


/***/ }),

/***/ 836:
/*!**************************************************!*\
  !*** ./lib/skillFlowNav/components/NavHeader.js ***!
  \**************************************************/
/***/ ((__unused_webpack_module, __webpack_exports__, __webpack_require__) => {

__webpack_require__.r(__webpack_exports__);
/* harmony export */ __webpack_require__.d(__webpack_exports__, {
/* harmony export */   "default": () => (/* binding */ NavHeader)
/* harmony export */ });
/* harmony import */ var react__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! react */ 959);
/* harmony import */ var react__WEBPACK_IMPORTED_MODULE_0___default = /*#__PURE__*/__webpack_require__.n(react__WEBPACK_IMPORTED_MODULE_0__);
/* harmony import */ var _microsoft_sp_loader__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @microsoft/sp-loader */ 414);
/* harmony import */ var _microsoft_sp_loader__WEBPACK_IMPORTED_MODULE_1___default = /*#__PURE__*/__webpack_require__.n(_microsoft_sp_loader__WEBPACK_IMPORTED_MODULE_1__);
/* harmony import */ var _NavHeader_module_scss__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! ./NavHeader.module.scss */ 396);



class NavHeader extends react__WEBPACK_IMPORTED_MODULE_0__.Component {
    constructor(props) {
        super(props);
        this.navTabs = [
            { id: 'accueil', label: 'Accueil Employé', icon: '🏠' },
            { id: 'dashboard', label: 'Dashboard RH', icon: '📊' },
            { id: 'suivi', label: 'Suivi Apprenant', icon: '👁️' },
            { id: 'demandes', label: 'Mes Demandes', icon: '📋' },
            { id: 'validation', label: 'Validation Manager', icon: '✅' },
            { id: 'validateur', label: 'Vue Validateur', icon: '🎬' },
            { id: 'publication', label: 'Publication RH', icon: '📢' },
            { id: 'collaborateurs', label: 'Collaborateurs', icon: '👥' }
        ];
        this.handleTabClick = (tabId) => {
            this.setState({ activeTab: tabId });
            // Vous pouvez ajouter la navigation ici
            // window.location.href = `/sites/skillflow/${tabId}`;
        };
        this.state = {
            activeTab: 'accueil'
        };
    }
    componentDidMount() {
        _microsoft_sp_loader__WEBPACK_IMPORTED_MODULE_1__.SPComponentLoader.loadCss('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&display=swap');
    }
    render() {
        const { activeTab } = this.state;
        return (react__WEBPACK_IMPORTED_MODULE_0__.createElement("div", { className: "beTabs" },
            react__WEBPACK_IMPORTED_MODULE_0__.createElement("div", { className: "beTabsLogo" },
                react__WEBPACK_IMPORTED_MODULE_0__.createElement("div", { className: "beeHexSm" }, "B"),
                react__WEBPACK_IMPORTED_MODULE_0__.createElement("div", { className: "beTabsBrand" },
                    "BEE",
                    react__WEBPACK_IMPORTED_MODULE_0__.createElement("b", null, "EXPERT"))),
            this.navTabs.map((tab) => (react__WEBPACK_IMPORTED_MODULE_0__.createElement("button", { key: tab.id, className: `beTnb ${activeTab === tab.id ? 'on' : ''}`, onClick: () => this.handleTabClick(tab.id), title: tab.label },
                tab.icon,
                " ",
                tab.label)))));
    }
}


/***/ }),

/***/ 396:
/*!**************************************************************!*\
  !*** ./lib/skillFlowNav/components/NavHeader.module.scss.js ***!
  \**************************************************************/
/***/ ((__unused_webpack_module, __webpack_exports__, __webpack_require__) => {

__webpack_require__.r(__webpack_exports__);
/* harmony export */ __webpack_require__.d(__webpack_exports__, {
/* harmony export */   "default": () => (__WEBPACK_DEFAULT_EXPORT__)
/* harmony export */ });
__webpack_require__(/*! ./NavHeader.module.css */ 624);
const styles = {
    beTabs: 'beTabs_4b8091bf',
    beTabsLogo: 'beTabsLogo_4b8091bf',
    beeHexSm: 'beeHexSm_4b8091bf',
    beTabsBrand: 'beTabsBrand_4b8091bf',
    beTnb: 'beTnb_4b8091bf',
    on: 'on_4b8091bf',
    slideDown: 'slideDown_4b8091bf',
    fadeUp: 'fadeUp_4b8091bf'
};
/* harmony default export */ const __WEBPACK_DEFAULT_EXPORT__ = (styles);


/***/ }),

/***/ 323:
/*!***********************************************************************************************************!*\
  !*** ./node_modules/@microsoft/sp-css-loader/node_modules/@microsoft/load-themed-styles/lib-es6/index.js ***!
  \***********************************************************************************************************/
/***/ ((__unused_webpack_module, __webpack_exports__, __webpack_require__) => {

__webpack_require__.r(__webpack_exports__);
/* harmony export */ __webpack_require__.d(__webpack_exports__, {
/* harmony export */   clearStyles: () => (/* binding */ clearStyles),
/* harmony export */   configureLoadStyles: () => (/* binding */ configureLoadStyles),
/* harmony export */   configureRunMode: () => (/* binding */ configureRunMode),
/* harmony export */   detokenize: () => (/* binding */ detokenize),
/* harmony export */   flush: () => (/* binding */ flush),
/* harmony export */   loadStyles: () => (/* binding */ loadStyles),
/* harmony export */   loadTheme: () => (/* binding */ loadTheme),
/* harmony export */   splitStyles: () => (/* binding */ splitStyles)
/* harmony export */ });
// Copyright (c) Microsoft Corporation. All rights reserved. Licensed under the MIT license.
// See LICENSE in the project root for license information.
var __assign = (undefined && undefined.__assign) || function () {
    __assign = Object.assign || function(t) {
        for (var s, i = 1, n = arguments.length; i < n; i++) {
            s = arguments[i];
            for (var p in s) if (Object.prototype.hasOwnProperty.call(s, p))
                t[p] = s[p];
        }
        return t;
    };
    return __assign.apply(this, arguments);
};
// Store the theming state in __themeState__ global scope for reuse in the case of duplicate
// load-themed-styles hosted on the page.
var _root = typeof window === 'undefined' ? __webpack_require__.g : window; // eslint-disable-line @typescript-eslint/no-explicit-any
// Nonce string to inject into script tag if one provided. This is used in CSP (Content Security Policy).
var _styleNonce = _root && _root.CSPSettings && _root.CSPSettings.nonce;
var _themeState = initializeThemeState();
/**
 * Matches theming tokens. For example, "[theme: themeSlotName, default: #FFF]" (including the quotes).
 */
var _themeTokenRegex = /[\'\"]\[theme:\s*(\w+)\s*(?:\,\s*default:\s*([\\"\']?[\.\,\(\)\#\-\s\w]*[\.\,\(\)\#\-\w][\"\']?))?\s*\][\'\"]/g;
var now = function () {
    return typeof performance !== 'undefined' && !!performance.now ? performance.now() : Date.now();
};
function measure(func) {
    var start = now();
    func();
    var end = now();
    _themeState.perf.duration += end - start;
}
/**
 * initialize global state object
 */
function initializeThemeState() {
    var state = _root.__themeState__ || {
        theme: undefined,
        lastStyleElement: undefined,
        registeredStyles: []
    };
    if (!state.runState) {
        state = __assign(__assign({}, state), { perf: {
                count: 0,
                duration: 0
            }, runState: {
                flushTimer: 0,
                mode: 0 /* Mode.sync */,
                buffer: []
            } });
    }
    if (!state.registeredThemableStyles) {
        state = __assign(__assign({}, state), { registeredThemableStyles: [] });
    }
    _root.__themeState__ = state;
    return state;
}
/**
 * Loads a set of style text. If it is registered too early, we will register it when the window.load
 * event is fired.
 * @param {string | ThemableArray} styles Themable style text to register.
 * @param {boolean} loadAsync When true, always load styles in async mode, irrespective of current sync mode.
 */
function loadStyles(styles, loadAsync) {
    if (loadAsync === void 0) { loadAsync = false; }
    measure(function () {
        var styleParts = Array.isArray(styles) ? styles : splitStyles(styles);
        var _a = _themeState.runState, mode = _a.mode, buffer = _a.buffer, flushTimer = _a.flushTimer;
        if (loadAsync || mode === 1 /* Mode.async */) {
            buffer.push(styleParts);
            if (!flushTimer) {
                _themeState.runState.flushTimer = asyncLoadStyles();
            }
        }
        else {
            applyThemableStyles(styleParts);
        }
    });
}
/**
 * Allows for customizable loadStyles logic. e.g. for server side rendering application
 * @param {(processedStyles: string, rawStyles?: string | ThemableArray) => void}
 * a loadStyles callback that gets called when styles are loaded or reloaded
 */
function configureLoadStyles(loadStylesFn) {
    _themeState.loadStyles = loadStylesFn;
}
/**
 * Configure run mode of load-themable-styles
 * @param mode load-themable-styles run mode, async or sync
 */
function configureRunMode(mode) {
    _themeState.runState.mode = mode;
}
/**
 * external code can call flush to synchronously force processing of currently buffered styles
 */
function flush() {
    measure(function () {
        var styleArrays = _themeState.runState.buffer.slice();
        _themeState.runState.buffer = [];
        var mergedStyleArray = [].concat.apply([], styleArrays);
        if (mergedStyleArray.length > 0) {
            applyThemableStyles(mergedStyleArray);
        }
    });
}
/**
 * register async loadStyles
 */
function asyncLoadStyles() {
    return setTimeout(function () {
        _themeState.runState.flushTimer = 0;
        flush();
    }, 0);
}
/**
 * Loads a set of style text. If it is registered too early, we will register it when the window.load event
 * is fired.
 * @param {string} styleText Style to register.
 * @param {IStyleRecord} styleRecord Existing style record to re-apply.
 */
function applyThemableStyles(stylesArray, styleRecord) {
    if (_themeState.loadStyles) {
        _themeState.loadStyles(resolveThemableArray(stylesArray).styleString, stylesArray);
    }
    else {
        registerStyles(stylesArray);
    }
}
/**
 * Registers a set theme tokens to find and replace. If styles were already registered, they will be
 * replaced.
 * @param {theme} theme JSON object of theme tokens to values.
 */
function loadTheme(theme) {
    _themeState.theme = theme;
    // reload styles.
    reloadStyles();
}
/**
 * Clear already registered style elements and style records in theme_State object
 * @param option - specify which group of registered styles should be cleared.
 * Default to be both themable and non-themable styles will be cleared
 */
function clearStyles(option) {
    if (option === void 0) { option = 3 /* ClearStyleOptions.all */; }
    if (option === 3 /* ClearStyleOptions.all */ || option === 2 /* ClearStyleOptions.onlyNonThemable */) {
        clearStylesInternal(_themeState.registeredStyles);
        _themeState.registeredStyles = [];
    }
    if (option === 3 /* ClearStyleOptions.all */ || option === 1 /* ClearStyleOptions.onlyThemable */) {
        clearStylesInternal(_themeState.registeredThemableStyles);
        _themeState.registeredThemableStyles = [];
    }
}
function clearStylesInternal(records) {
    records.forEach(function (styleRecord) {
        var styleElement = styleRecord && styleRecord.styleElement;
        if (styleElement && styleElement.parentElement) {
            styleElement.parentElement.removeChild(styleElement);
        }
    });
}
/**
 * Reloads styles.
 */
function reloadStyles() {
    if (_themeState.theme) {
        var themableStyles = [];
        for (var _i = 0, _a = _themeState.registeredThemableStyles; _i < _a.length; _i++) {
            var styleRecord = _a[_i];
            themableStyles.push(styleRecord.themableStyle);
        }
        if (themableStyles.length > 0) {
            clearStyles(1 /* ClearStyleOptions.onlyThemable */);
            applyThemableStyles([].concat.apply([], themableStyles));
        }
    }
}
/**
 * Find theme tokens and replaces them with provided theme values.
 * @param {string} styles Tokenized styles to fix.
 */
function detokenize(styles) {
    if (styles) {
        styles = resolveThemableArray(splitStyles(styles)).styleString;
    }
    return styles;
}
/**
 * Resolves ThemingInstruction objects in an array and joins the result into a string.
 * @param {ThemableArray} splitStyleArray ThemableArray to resolve and join.
 */
function resolveThemableArray(splitStyleArray) {
    var theme = _themeState.theme;
    var themable = false;
    // Resolve the array of theming instructions to an array of strings.
    // Then join the array to produce the final CSS string.
    var resolvedArray = (splitStyleArray || []).map(function (currentValue) {
        var themeSlot = currentValue.theme;
        if (themeSlot) {
            themable = true;
            // A theming annotation. Resolve it.
            var themedValue = theme ? theme[themeSlot] : undefined;
            var defaultValue = currentValue.defaultValue || 'inherit';
            // Warn to console if we hit an unthemed value even when themes are provided, but only if "DEBUG" is true.
            // Allow the themedValue to be undefined to explicitly request the default value.
            if (theme &&
                !themedValue &&
                console &&
                !(themeSlot in theme) &&
                "boolean" !== 'undefined' &&
                true) {
                console.warn("Theming value not provided for \"".concat(themeSlot, "\". Falling back to \"").concat(defaultValue, "\"."));
            }
            return themedValue || defaultValue;
        }
        else {
            // A non-themable string. Preserve it.
            return currentValue.rawString;
        }
    });
    return {
        styleString: resolvedArray.join(''),
        themable: themable
    };
}
/**
 * Split tokenized CSS into an array of strings and theme specification objects
 * @param {string} styles Tokenized styles to split.
 */
function splitStyles(styles) {
    var result = [];
    if (styles) {
        var pos = 0; // Current position in styles.
        var tokenMatch = void 0;
        while ((tokenMatch = _themeTokenRegex.exec(styles))) {
            var matchIndex = tokenMatch.index;
            if (matchIndex > pos) {
                result.push({
                    rawString: styles.substring(pos, matchIndex)
                });
            }
            result.push({
                theme: tokenMatch[1],
                defaultValue: tokenMatch[2] // May be undefined
            });
            // index of the first character after the current match
            pos = _themeTokenRegex.lastIndex;
        }
        // Push the rest of the string after the last match.
        result.push({
            rawString: styles.substring(pos)
        });
    }
    return result;
}
/**
 * Registers a set of style text. If it is registered too early, we will register it when the
 * window.load event is fired.
 * @param {ThemableArray} styleArray Array of IThemingInstruction objects to register.
 * @param {IStyleRecord} styleRecord May specify a style Element to update.
 */
function registerStyles(styleArray) {
    if (typeof document === 'undefined') {
        return;
    }
    var head = document.getElementsByTagName('head')[0];
    var styleElement = document.createElement('style');
    var _a = resolveThemableArray(styleArray), styleString = _a.styleString, themable = _a.themable;
    styleElement.setAttribute('data-load-themed-styles', 'true');
    if (_styleNonce) {
        styleElement.setAttribute('nonce', _styleNonce);
    }
    styleElement.appendChild(document.createTextNode(styleString));
    _themeState.perf.count++;
    head.appendChild(styleElement);
    var ev = document.createEvent('HTMLEvents');
    ev.initEvent('styleinsert', true /* bubbleEvent */, false /* cancelable */);
    ev.args = {
        newStyle: styleElement
    };
    document.dispatchEvent(ev);
    var record = {
        styleElement: styleElement,
        themableStyle: styleArray
    };
    if (themable) {
        _themeState.registeredThemableStyles.push(record);
    }
    else {
        _themeState.registeredStyles.push(record);
    }
}


/***/ }),

/***/ 841:
/*!*************************************************!*\
  !*** external "@microsoft/sp-application-base" ***!
  \*************************************************/
/***/ ((module) => {

module.exports = __WEBPACK_EXTERNAL_MODULE__841__;

/***/ }),

/***/ 676:
/*!*********************************************!*\
  !*** external "@microsoft/sp-core-library" ***!
  \*********************************************/
/***/ ((module) => {

module.exports = __WEBPACK_EXTERNAL_MODULE__676__;

/***/ }),

/***/ 414:
/*!***************************************!*\
  !*** external "@microsoft/sp-loader" ***!
  \***************************************/
/***/ ((module) => {

module.exports = __WEBPACK_EXTERNAL_MODULE__414__;

/***/ }),

/***/ 959:
/*!************************!*\
  !*** external "react" ***!
  \************************/
/***/ ((module) => {

module.exports = __WEBPACK_EXTERNAL_MODULE__959__;

/***/ }),

/***/ 398:
/*!****************************!*\
  !*** external "react-dom" ***!
  \****************************/
/***/ ((module) => {

module.exports = __WEBPACK_EXTERNAL_MODULE__398__;

/***/ })

/******/ 	});
/************************************************************************/
/******/ 	// The module cache
/******/ 	var __webpack_module_cache__ = {};
/******/ 	
/******/ 	// The require function
/******/ 	function __webpack_require__(moduleId) {
/******/ 		// Check if module is in cache
/******/ 		var cachedModule = __webpack_module_cache__[moduleId];
/******/ 		if (cachedModule !== undefined) {
/******/ 			return cachedModule.exports;
/******/ 		}
/******/ 		// Create a new module (and put it into the cache)
/******/ 		var module = __webpack_module_cache__[moduleId] = {
/******/ 			// no module.id needed
/******/ 			// no module.loaded needed
/******/ 			exports: {}
/******/ 		};
/******/ 	
/******/ 		// Execute the module function
/******/ 		__webpack_modules__[moduleId](module, module.exports, __webpack_require__);
/******/ 	
/******/ 		// Return the exports of the module
/******/ 		return module.exports;
/******/ 	}
/******/ 	
/************************************************************************/
/******/ 	/* webpack/runtime/compat get default export */
/******/ 	(() => {
/******/ 		// getDefaultExport function for compatibility with non-harmony modules
/******/ 		__webpack_require__.n = (module) => {
/******/ 			var getter = module && module.__esModule ?
/******/ 				() => (module['default']) :
/******/ 				() => (module);
/******/ 			__webpack_require__.d(getter, { a: getter });
/******/ 			return getter;
/******/ 		};
/******/ 	})();
/******/ 	
/******/ 	/* webpack/runtime/define property getters */
/******/ 	(() => {
/******/ 		// define getter functions for harmony exports
/******/ 		__webpack_require__.d = (exports, definition) => {
/******/ 			for(var key in definition) {
/******/ 				if(__webpack_require__.o(definition, key) && !__webpack_require__.o(exports, key)) {
/******/ 					Object.defineProperty(exports, key, { enumerable: true, get: definition[key] });
/******/ 				}
/******/ 			}
/******/ 		};
/******/ 	})();
/******/ 	
/******/ 	/* webpack/runtime/global */
/******/ 	(() => {
/******/ 		__webpack_require__.g = (function() {
/******/ 			if (typeof globalThis === 'object') return globalThis;
/******/ 			try {
/******/ 				return this || new Function('return this')();
/******/ 			} catch (e) {
/******/ 				if (typeof window === 'object') return window;
/******/ 			}
/******/ 		})();
/******/ 	})();
/******/ 	
/******/ 	/* webpack/runtime/hasOwnProperty shorthand */
/******/ 	(() => {
/******/ 		__webpack_require__.o = (obj, prop) => (Object.prototype.hasOwnProperty.call(obj, prop))
/******/ 	})();
/******/ 	
/******/ 	/* webpack/runtime/make namespace object */
/******/ 	(() => {
/******/ 		// define __esModule on exports
/******/ 		__webpack_require__.r = (exports) => {
/******/ 			if(typeof Symbol !== 'undefined' && Symbol.toStringTag) {
/******/ 				Object.defineProperty(exports, Symbol.toStringTag, { value: 'Module' });
/******/ 			}
/******/ 			Object.defineProperty(exports, '__esModule', { value: true });
/******/ 		};
/******/ 	})();
/******/ 	
/************************************************************************/
var __webpack_exports__ = {};
// This entry need to be wrapped in an IIFE because it need to be isolated against other modules in the chunk.
(() => {
/*!***************************************************************!*\
  !*** ./lib/skillFlowNav/SkillFlowNavApplicationCustomizer.js ***!
  \***************************************************************/
__webpack_require__.r(__webpack_exports__);
/* harmony export */ __webpack_require__.d(__webpack_exports__, {
/* harmony export */   "default": () => (/* binding */ SkillFlowNavApplicationCustomizer)
/* harmony export */ });
/* harmony import */ var _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__ = __webpack_require__(/*! @microsoft/sp-core-library */ 676);
/* harmony import */ var _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0___default = /*#__PURE__*/__webpack_require__.n(_microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__);
/* harmony import */ var _microsoft_sp_application_base__WEBPACK_IMPORTED_MODULE_1__ = __webpack_require__(/*! @microsoft/sp-application-base */ 841);
/* harmony import */ var _microsoft_sp_application_base__WEBPACK_IMPORTED_MODULE_1___default = /*#__PURE__*/__webpack_require__.n(_microsoft_sp_application_base__WEBPACK_IMPORTED_MODULE_1__);
/* harmony import */ var react_dom__WEBPACK_IMPORTED_MODULE_2__ = __webpack_require__(/*! react-dom */ 398);
/* harmony import */ var react_dom__WEBPACK_IMPORTED_MODULE_2___default = /*#__PURE__*/__webpack_require__.n(react_dom__WEBPACK_IMPORTED_MODULE_2__);
/* harmony import */ var react__WEBPACK_IMPORTED_MODULE_3__ = __webpack_require__(/*! react */ 959);
/* harmony import */ var react__WEBPACK_IMPORTED_MODULE_3___default = /*#__PURE__*/__webpack_require__.n(react__WEBPACK_IMPORTED_MODULE_3__);
/* harmony import */ var _components_NavHeader__WEBPACK_IMPORTED_MODULE_4__ = __webpack_require__(/*! ./components/NavHeader */ 836);





const LOG_SOURCE = 'SkillFlowNavApplicationCustomizer';
/**
 * SkillFlow Global Navigation - Application Customizer
 * Version: 1.0.1 - FULLY FUNCTIONAL
 *
 * Features:
 * - Global header with portal navigation
 * - Multi-portal quick access (Employee, Manager, RH, Trainer, Admin)
 * - User profile integration
 * - Responsive design
 *
 * Status: Deployed in separate navbar project
 */
class SkillFlowNavApplicationCustomizer extends _microsoft_sp_application_base__WEBPACK_IMPORTED_MODULE_1__.BaseApplicationCustomizer {
    onInit() {
        try {
            _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__.Log.info(LOG_SOURCE, '✅ SkillFlowNav - Initializing Application Customizer');
            // Initialize placeholder
            if (!this.context.placeholderProvider) {
                _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__.Log.warn(LOG_SOURCE, '⚠️ Placeholder provider not available - feature disabled');
                return Promise.resolve();
            }
            // Request header placeholder
            this.headerPlaceholder = this.context.placeholderProvider.tryCreateContent(_microsoft_sp_application_base__WEBPACK_IMPORTED_MODULE_1__.PlaceholderName.Top, { onDispose: this.onDispose.bind(this) });
            if (!this.headerPlaceholder) {
                _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__.Log.warn(LOG_SOURCE, '⚠️ Top placeholder not available');
                return Promise.resolve();
            }
            // Render navigation header
            this.renderNavHeader();
            _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__.Log.info(LOG_SOURCE, '✅ SkillFlowNav initialized successfully');
            return Promise.resolve();
        }
        catch (error) {
            _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__.Log.error(LOG_SOURCE, new Error(`Initialization failed: ${error}`));
            return Promise.reject(error);
        }
    }
    renderNavHeader() {
        try {
            if (!this.headerPlaceholder) {
                _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__.Log.warn(LOG_SOURCE, '⚠️ Header placeholder undefined - cannot render');
                return;
            }
            // Create NavHeader React component
            const navHeaderProps = {
                context: this.context
            };
            const navHeaderElement = react__WEBPACK_IMPORTED_MODULE_3__.createElement(_components_NavHeader__WEBPACK_IMPORTED_MODULE_4__["default"], navHeaderProps);
            // Render component to placeholder
            if (this.headerPlaceholder.domElement) {
                react_dom__WEBPACK_IMPORTED_MODULE_2__.render(navHeaderElement, this.headerPlaceholder.domElement);
                _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__.Log.info(LOG_SOURCE, '✅ NavHeader rendered successfully');
            }
        }
        catch (error) {
            _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__.Log.error(LOG_SOURCE, new Error(`Failed to render NavHeader: ${error}`));
        }
    }
    onDispose() {
        var _a;
        _microsoft_sp_core_library__WEBPACK_IMPORTED_MODULE_0__.Log.info(LOG_SOURCE, 'Disposing SkillFlowNav');
        if ((_a = this.headerPlaceholder) === null || _a === void 0 ? void 0 : _a.domElement) {
            react_dom__WEBPACK_IMPORTED_MODULE_2__.unmountComponentAtNode(this.headerPlaceholder.domElement);
        }
    }
}

})();

/******/ 	return __webpack_exports__;
/******/ })()
;
});;
//# sourceMappingURL=skillflow-nav-bundle.js.map