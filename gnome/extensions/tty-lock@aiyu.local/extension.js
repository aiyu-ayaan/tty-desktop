// tty lock screen: restyles GNOME's unlock dialog. The look is in stylesheet.css (every rule is scoped to the
// unlock dialog); this file only rewrites the clock's date and hint text.
import GLib from 'gi://GLib';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension, InjectionManager} from 'resource:///org/gnome/shell/extensions/extension.js';

// "sat 19 dec 2026 · aiyu@hostname", like `date` in a prompt
const dateLine = () => `${GLib.DateTime.new_now_local().format('%a %d %b %Y').toLowerCase()}  ·  ` +
    `${GLib.get_user_name()}@${GLib.get_host_name()}`;

function restyle(clock) {
    if (!clock || clock._ttyLock)
        return;
    clock._ttyLock = true;
    const setDate = () => (clock._date.text = dateLine());
    // connected after the dialog's own handler, so this text wins on every tick
    clock._wallClock.connectObject('notify::clock', setDate, clock);
    clock._hint.connectObject('notify::text', () => {
        const t = clock._hint.text;
        if (t && !t.startsWith('$ '))
            clock._hint.text = `$ ${t.toLowerCase()}`;
    }, clock);
    setDate();
    clock._hint.notify('text');
}

export default class TtyLock extends Extension {
    enable() {
        this._injections = new InjectionManager();
        const shield = Main.screenShield;
        this._injections.overrideMethod(shield, '_ensureUnlockDialog', original => function (...args) {
            const ret = original.apply(this, args);
            restyle(this._dialog?._clock);
            return ret;
        });
        restyle(shield._dialog?._clock);
    }

    disable() {
        // Runs at logout only (session-modes keeps it on while locked). A clock we restyled goes with its dialog.
        this._injections.clear();
        this._injections = null;
    }
}
