// Notification banners at the top left, center or right (replaces notification-position@drugo.dev,
// which has no GNOME 51 release). Shell 51 slides banners in from the top, so only top positions exist.
import Clutter from 'gi://Clutter';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

const ALIGN = {left: Clutter.ActorAlign.START, center: Clutter.ActorAlign.CENTER, right: Clutter.ActorAlign.END};

export class Banners {
    constructor(settings) {
        this._settings = settings;
        this._original = Main.messageTray.bannerAlignment;
        const apply = () => {
            Main.messageTray.bannerAlignment = ALIGN[settings.get_string('banner-position')] ?? this._original;
        };
        settings.connectObject('changed::banner-position', apply, this);
        apply();
    }

    destroy() {
        this._settings.disconnectObject(this);
        Main.messageTray.bannerAlignment = this._original;
    }
}
