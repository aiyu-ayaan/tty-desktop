// Column tiling. Super+T turns live tiling on or off for the current workspace: while on, windows that open,
// close or (un)minimise re-tile every monitor into columns. Super+Shift+[ / ] narrow / widen the focused column,
// Super+Shift+H/L swap the focused window with its neighbour.
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Meta from 'gi://Meta';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {columns, pickDirectional} from './util.js';

// Mutter 49 dropped get_maximized()/MaximizeFlags args; support both.
export const isMax = w => w.is_maximized ? w.is_maximized() : w.get_maximized() === Meta.MaximizeFlags.BOTH;
export const doMax = w => w.get_maximized ? w.maximize(Meta.MaximizeFlags.BOTH) : w.maximize();
export const unMax = w => w.get_maximized ? w.unmaximize(Meta.MaximizeFlags.BOTH) : w.unmaximize();

export const SCRATCH_ROLE = 'tty-scratchpad';
const STEP = 0.25, MIN_WEIGHT = 0.25, MAX_WEIGHT = 4;

const center = r => ({x: r.x + r.width / 2, y: r.y + r.height / 2});
const tileable = w => w.get_window_type() === Meta.WindowType.NORMAL && !w.get_transient_for() &&
    !w.minimized && !w.is_on_all_workspaces() && w.allows_resize() && w.get_role() !== SCRATCH_ROLE &&
    w.get_compositor_private() !== null;
const activeWorkspace = () => global.workspace_manager.get_active_workspace();

function place(w, r) {
    if (w.is_fullscreen())
        w.unmake_fullscreen();
    if (isMax(w))
        unMax(w);
    w.move_resize_frame(true, r.x, r.y, r.width, r.height);
}

const osd = text => Main.osdWindowManager.showAll(Gio.ThemedIcon.new('view-grid-symbolic'), text, null, null);

export class Tiler {
    constructor() {
        this._live = new Set(); // workspaces with live tiling on
        for (const signal of ['map', 'destroy', 'minimize', 'unminimize'])
            global.window_manager.connectObject(signal, () => this._queue(), this);
        global.workspace_manager.connectObject('active-workspace-changed', () => this._queue(), this);
    }

    // Coalesce bursts (an app opening three windows) into one re-tile, after mutter has placed them.
    _queue() {
        if (this._idle || !this._live.has(activeWorkspace()))
            return;
        this._idle = GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE, () => {
            this._idle = 0;
            if (this._live.has(activeWorkspace()))
                this.tile();
            return GLib.SOURCE_REMOVE;
        });
    }

    // Every monitor of the workspace becomes columns, ordered by where the windows are now (left to right).
    tile(ws = activeWorkspace()) {
        const wins = ws.list_windows().filter(tileable);
        for (let m = 0; m < global.display.get_n_monitors(); m++) {
            const col = wins.filter(w => w.get_monitor() === m)
                .sort((a, b) => center(a.get_frame_rect()).x - center(b.get_frame_rect()).x);
            if (col.length)
                columns(ws.get_work_area_for_monitor(m), col.map(w => w._ttyWeight ?? 1)).forEach((r, i) => place(col[i], r));
        }
    }

    toggle() {
        const ws = activeWorkspace();
        if (this._live.delete(ws)) {
            osd('tiling off');
            return;
        }
        this._live.add(ws);
        this.tile(ws);
        osd('tiling on');
    }

    resize(sign) {
        const w = global.display.focus_window;
        if (!w || !tileable(w))
            return;
        w._ttyWeight = Math.min(MAX_WEIGHT, Math.max(MIN_WEIGHT, (w._ttyWeight ?? 1) + sign * STEP));
        this.tile();
    }

    swap(dx) {
        const cur = global.display.focus_window;
        if (!cur)
            return;
        const others = activeWorkspace().list_windows().filter(w => w !== cur && tileable(w));
        const other = pickDirectional(center(cur.get_frame_rect()),
            others.map(w => ({w, ...center(w.get_frame_rect())})), dx)?.w;
        if (!other)
            return;
        const a = cur.get_frame_rect(), b = other.get_frame_rect();
        [cur._ttyWeight, other._ttyWeight] = [other._ttyWeight, cur._ttyWeight]; // widths stay with the slots
        place(cur, b);
        place(other, a);
    }

    destroy() {
        global.window_manager.disconnectObject(this);
        global.workspace_manager.disconnectObject(this);
        if (this._idle)
            GLib.source_remove(this._idle);
        this._live.clear();
    }
}
