// Login screen wallpaper, one cover-scaled copy per monitor. Ubuntu's com.ubuntu.login-screen picture is painted on
// one actor that spans every screen, so mixed layouts (portrait + laptop + 1440p) got one stretched image.
import St from 'gi://St';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

const WALLPAPER = 'file:///usr/share/backgrounds/tty-mocha.png'; // installed by gnome/login-screen.sh

export default class TtyGreeter extends Extension {
    enable() {
        // The login dialog lives in the screen shield's dialog group; without a shield, go under everything.
        this._parent = Main.screenShield?._lockDialogGroup ?? Main.layoutManager.screenShieldGroup;
        this._walls = [];
        Main.layoutManager.connectObject('monitors-changed', () => this._build(), this);
        this._build();
    }

    _build() {
        this._walls.forEach(w => w.destroy());
        this._walls = Main.layoutManager.monitors.map(m => {
            const wall = new St.Widget({
                x: m.x, y: m.y, width: m.width, height: m.height,
                style: `background-image: url("${WALLPAPER}"); background-size: cover; background-position: center;`,
            });
            this._parent.insert_child_at_index(wall, 0);
            return wall;
        });
    }

    disable() {
        Main.layoutManager.disconnectObject(this);
        this._walls.forEach(w => w.destroy());
        this._walls = [];
    }
}
