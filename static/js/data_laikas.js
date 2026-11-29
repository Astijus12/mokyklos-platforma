/* Datos ir laiko laukai pagal Lietuvos standartą: data MMMM-MM-DD, laikas 24 valandų formatu (VV:MM).
 *
 * Naršyklės laukai <input type="date|time"> datą ir laiką rodo pagal naršyklės kalbą (pvz., anglų –
 * 12/04/2026 ir 02:00 PM), o tamsiame fone jų kalendoriaus ir laikrodžio piktogramos nematomos. Todėl
 * šie laukai pakeičiami „flatpickr“ kalendoriumi lietuvių kalba (savaitė prasideda pirmadienį), o
 * piktogramos nupiešiamos style.css (abiem temoms). Serveriui siunčiamos reikšmės nesikeičia:
 * 2026-12-04 ir 14:00. Jei biblioteka neįkelta, lieka naršyklės laukai.
 */
(function () {
    'use strict';

    function paruosti(laukas, laikas) {
        const nustatymai = {
            locale: 'lt',
            allowInput: true,      // datą ar laiką galima ir įvesti klaviatūra
            disableMobile: true,   // ir telefone rodomas tas pats lietuviškas kalendorius
        };
        if (laikas) {
            Object.assign(nustatymai, {
                enableTime: true, noCalendar: true, time_24hr: true, dateFormat: 'H:i', minuteIncrement: 5,
            });
        } else {
            Object.assign(nustatymai, {
                dateFormat: 'Y-m-d', minDate: laukas.min || null, maxDate: laukas.max || null,
            });
        }
        laukas.type = 'text';
        laukas.classList.add(laikas ? 'lt-laikas' : 'lt-data');
        laukas.setAttribute('autocomplete', 'off');
        if (!laukas.placeholder) laukas.placeholder = laikas ? 'VV:MM' : 'MMMM-MM-DD';
        flatpickr(laukas, nustatymai);
    }

    document.addEventListener('DOMContentLoaded', function () {
        if (typeof flatpickr === 'undefined') return;
        document.querySelectorAll('input[type="date"]').forEach(function (l) { paruosti(l, false); });
        document.querySelectorAll('input[type="time"]').forEach(function (l) { paruosti(l, true); });
    });
})();
