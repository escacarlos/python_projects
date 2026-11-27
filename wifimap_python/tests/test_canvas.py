from types import SimpleNamespace

import numpy as np
from PySide6.QtCore import QPointF, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QScrollArea

from wifimap.model import MapModel
from wifimap.window import (
    MainWindow,
    MapCanvas,
    _anchored_scroll_value,
    _axis_ticks,
    _snap_to_grid,
    _view_offset_after_scroll,
)


def _app() -> QApplication:
    return QApplication.instance() or QApplication([])


def _event(x: int, y: int, *, button=None, buttons=Qt.MouseButton.NoButton):
    return SimpleNamespace(
        position=lambda: QPointF(x, y),
        button=lambda: button,
        buttons=lambda: buttons,
    )


def test_selection_survives_click_and_map_refresh() -> None:
    _app()
    model = MapModel(30, 30)
    point = model.add_access_point(10, 12, 2.4, 15)
    canvas = MapCanvas()
    canvas.set_map(model)
    selected = []
    canvas.element_selected.connect(selected.append)
    px, py = canvas._screen_point(point.x, point.y)

    canvas.mousePressEvent(_event(px, py, button=Qt.MouseButton.LeftButton))
    canvas.mouseReleaseEvent(_event(px, py, button=Qt.MouseButton.LeftButton))
    canvas.set_map(model)

    assert selected == [point]
    assert canvas.selected_id == point.id
    canvas.close()


def test_barrier_can_be_selected_from_its_drawn_line() -> None:
    _app()
    model = MapModel(30, 30)
    barrier = model.add_barrier(4, 8, 20, 8, 20, "Brick")
    canvas = MapCanvas()
    canvas.set_map(model)
    selected = []
    canvas.element_selected.connect(selected.append)
    px, py = canvas._screen_point(12, 8)

    canvas.mousePressEvent(_event(px, py, button=Qt.MouseButton.LeftButton))
    canvas.mouseReleaseEvent(_event(px, py, button=Qt.MouseButton.LeftButton))

    assert selected == [barrier]
    assert canvas.selected_id == barrier.id
    canvas.close()


def test_drag_shows_live_preview_and_emits_move_on_release() -> None:
    _app()
    model = MapModel(30, 30)
    point = model.add_access_point(10, 12, 2.4, 15)
    canvas = MapCanvas()
    canvas.set_map(model)
    moved = []
    canvas.point_clicked.connect(lambda x, y, is_move: moved.append((x, y, is_move)))
    start = canvas._screen_point(point.x, point.y)
    destination = canvas._screen_point(15, 17)

    canvas.mousePressEvent(_event(*start, button=Qt.MouseButton.LeftButton))
    canvas.mouseMoveEvent(_event(*destination, buttons=Qt.MouseButton.LeftButton))
    assert canvas._preview_point(point) == (15, 17)
    canvas.mouseReleaseEvent(_event(*destination, button=Qt.MouseButton.LeftButton))

    assert moved == [(15, 17, True)]
    assert canvas.drag_preview is None
    canvas.close()


def test_configurable_grid_snaps_access_point_and_barriers_by_orientation() -> None:
    _app()
    model = MapModel(30, 30)
    point = model.add_access_point(10, 10, 2.4, 15)
    horizontal = model.add_barrier(4, 8, 20, 8, 20, "Brick")
    vertical = model.add_barrier(8, 4, 8, 20, 20, "Brick")
    canvas = MapCanvas()
    canvas.set_map(model)
    canvas.set_grid_spacing(5)
    canvas.snap_grid = True
    moved = []
    canvas.point_clicked.connect(lambda x, y, is_move: moved.append((x, y, is_move)))

    start = canvas._screen_point(point.x, point.y)
    destination = canvas._screen_point(13, 17)
    canvas.mousePressEvent(_event(*start, button=Qt.MouseButton.LeftButton))
    canvas.mouseMoveEvent(_event(*destination, buttons=Qt.MouseButton.LeftButton))
    assert canvas.drag_preview == (15, 15)
    canvas.mouseReleaseEvent(_event(*destination, button=Qt.MouseButton.LeftButton))
    assert moved[-1] == (15, 15, True)

    for barrier, start_position, end_position, expected in (
        (horizontal, (10, 8), (14, 13), (14, 15)),
        (vertical, (8, 10), (13, 14), (15, 14)),
    ):
        start = canvas._screen_point(*start_position)
        destination = canvas._screen_point(*end_position)
        canvas.mousePressEvent(_event(*start, button=Qt.MouseButton.LeftButton))
        canvas.mouseMoveEvent(_event(*destination, buttons=Qt.MouseButton.LeftButton))
        assert canvas.drag_preview == expected
        canvas.mouseReleaseEvent(_event(*destination, button=Qt.MouseButton.LeftButton))
        assert moved[-1] == (*expected, True)

    canvas.close()


def test_grid_spacing_control_updates_grid_and_boundary_snapping() -> None:
    app = _app()
    window = MainWindow()
    window.grid_spacing_spin.setValue(5)
    window.snap_check.setChecked(True)

    assert window.canvas.grid_spacing == 5
    assert window.canvas.snap_grid
    assert window.snap_check.text() == "Snap to grid"
    assert _snap_to_grid((29, 29), 30, 30, 5) == (25, 25)
    assert _snap_to_grid((29, 29), 30, 30, 10) == (20, 20)
    try:
        window.canvas.set_grid_spacing(0)
    except ValueError as error:
        assert "positive" in str(error)
    else:
        raise AssertionError("Expected non-positive grid spacing to be rejected")

    window._thread_pool.waitForDone(3000)
    window.close()
    app.processEvents()


def test_visible_grid_lines_follow_configured_spacing() -> None:
    app = _app()
    canvas = MapCanvas()
    canvas.set_map(MapModel(30, 30))
    canvas.set_grid_spacing(5)
    canvas.show()
    app.processEvents()
    canvas.repaint()

    image = canvas.grab().toImage()
    scale = image.devicePixelRatio()
    grid_x = round(150 * scale)
    sample_y = round(100 * scale)
    background_pixel = image.pixelColor(round(145 * scale), sample_y)
    grid_pixels = [
        image.pixelColor(x, sample_y)
        for x in range(grid_x - 2, grid_x + 3)
    ]
    assert any(pixel != background_pixel for pixel in grid_pixels)

    canvas.set_grid_spacing(10)
    app.processEvents()
    canvas.repaint()
    image = canvas.grab().toImage()
    grid_pixels = [
        image.pixelColor(x, sample_y)
        for x in range(grid_x - 2, grid_x + 3)
    ]
    assert all(pixel == background_pixel for pixel in grid_pixels)
    canvas.close()


def test_barrier_can_be_drawn_by_dragging() -> None:
    _app()
    canvas = MapCanvas()
    canvas.mode = "draw-barrier"
    drawn = []
    canvas.barrier_drawn.connect(lambda *coordinates: drawn.append(coordinates))
    start = canvas._screen_point(4, 8)
    end = canvas._screen_point(20, 12)

    canvas.mousePressEvent(_event(*start, button=Qt.MouseButton.LeftButton))
    canvas.mouseMoveEvent(_event(*end, buttons=Qt.MouseButton.LeftButton))
    assert canvas.barrier_preview == (20, 12)
    canvas.mouseReleaseEvent(_event(*end, button=Qt.MouseButton.LeftButton))

    assert drawn == [(4, 8, 20, 8)]
    assert canvas.barrier_start is None
    canvas.close()


def test_fit_to_view_shows_full_500_by_500_map() -> None:
    _app()
    scroll = QScrollArea()
    canvas = MapCanvas()
    canvas.set_map(MapModel(500, 500))
    scroll.setWidget(canvas)
    scroll.resize(900, 700)
    scroll.show()
    QApplication.processEvents()

    canvas.fit_to_view()
    QApplication.processEvents()

    assert canvas.width() <= scroll.viewport().width()
    assert canvas.height() <= scroll.viewport().height()
    assert canvas.cell_size < 2
    scroll.close()


def test_axis_ticks_show_ten_divisions_over_full_map_extent() -> None:
    assert _axis_ticks(500) == tuple(range(0, 501, 50))
    ticks = _axis_ticks(85)
    assert ticks[0] == 0
    assert ticks[-1] == 85
    assert len(ticks) == 11
    assert max(b - a for a, b in zip(ticks, ticks[1:])) - min(
        b - a for a, b in zip(ticks, ticks[1:])
    ) <= 1


def test_zoom_scroll_adjustment_keeps_canvas_point_under_cursor() -> None:
    old_scroll = 500
    cursor_on_canvas = 700
    map_origin = 70
    ratio = 1.2

    desired_scroll = _anchored_scroll_value(
        old_scroll, cursor_on_canvas, map_origin, ratio, 0
    )
    new_scroll = round(desired_scroll)
    view_offset = _view_offset_after_scroll(0, new_scroll, desired_scroll)
    before = cursor_on_canvas - old_scroll
    after = map_origin + view_offset + (cursor_on_canvas - map_origin) * ratio - new_scroll

    assert abs(after - before) <= 1


def test_zoom_anchors_cursor_outside_map_when_scrollbars_are_unavailable() -> None:
    app = _app()
    scroll = QScrollArea()
    canvas = MapCanvas()
    canvas.set_map(MapModel(30, 30))
    scroll.setWidget(canvas)
    scroll.resize(900, 700)
    scroll.show()
    app.processEvents()

    assert scroll.horizontalScrollBar().maximum() == 0
    assert scroll.verticalScrollBar().maximum() == 0
    cursor = QPointF(20, 20)
    before = (
        (cursor.x() - 70 - canvas._view_offset_x) / canvas.cell_size,
        (cursor.y() - 35 - canvas._view_offset_y) / canvas.cell_size,
    )
    event = SimpleNamespace(
        position=lambda: cursor,
        angleDelta=lambda: SimpleNamespace(y=lambda: 120),
    )
    canvas.wheelEvent(event)
    app.processEvents()
    after = (
        (cursor.x() - 70 - canvas._view_offset_x) / canvas.cell_size,
        (cursor.y() - 35 - canvas._view_offset_y) / canvas.cell_size,
    )

    assert abs(after[0] - before[0]) < 1e-9
    assert abs(after[1] - before[1]) < 1e-9
    assert canvas._view_offset_x != 0
    assert canvas._view_offset_y != 0
    scroll.close()


def test_zoom_offset_is_applied_once_to_access_points_and_barriers() -> None:
    app = _app()
    model = MapModel(20, 20)
    point = model.add_access_point(10, 10, 2.4, 15)
    barrier = model.add_barrier(4, 4, 4, 12, 20, "Brick")
    canvas = MapCanvas()
    canvas.set_map(model)
    canvas._view_offset_x = 20
    canvas._view_offset_y = 10
    canvas._update_size()
    canvas.show()
    app.processEvents()

    pixel_x, pixel_y = canvas._screen_point(point.x, point.y)
    image = canvas.grab().toImage()
    scale = image.devicePixelRatio()
    point_color = image.pixelColor(round(pixel_x * scale), round(pixel_y * scale)).name()
    barrier_x, barrier_y = canvas._screen_point(barrier.x1, 8)
    barrier_color = image.pixelColor(
        round(barrier_x * scale), round(barrier_y * scale)
    ).name()

    assert point_color == "#111827"
    assert barrier_color == "#e87816"
    canvas.close()


def test_sampled_heatmap_is_scaled_by_canvas_and_hover_uses_sampled_cells() -> None:
    app = _app()
    model = MapModel(10, 8)
    canvas = MapCanvas()
    canvas.set_map(model)
    signal = np.full((5, 4), -100.0)
    signal[4, 3] = -40.0
    canvas.set_heatmap(signal, sample_step=2)
    canvas.show()
    app.processEvents()
    canvas.repaint()

    px, py = canvas._screen_point(9, 7)
    canvas.mouseMoveEvent(_event(px, py))
    assert "Cell (9, 7) · -40.00 dBm" in canvas.toolTip()
    canvas.close()


def test_copy_paste_access_point_and_barrier_with_boundary_fallback() -> None:
    app = _app()
    window = MainWindow()
    window.model = MapModel(30, 30)
    point = window.model.add_access_point(10, 10, 5.0, 18)
    window.canvas.set_map(window.model)
    window.canvas.selected_id = point.id

    window._copy_selected()
    window._paste()

    pasted_point = next(item for item in window.model.access_points if item.id != point.id)
    assert (pasted_point.x, pasted_point.y) == (15, 15)
    assert (pasted_point.frequency, pasted_point.power) == (5.0, 18)
    assert window.canvas.selected_id == pasted_point.id

    barrier = window.model.add_barrier(20, 27, 28, 27, 14, "Brick")
    window.canvas.set_map(window.model)
    window.canvas.selected_id = barrier.id
    window._copy_selected()
    window._paste()

    pasted_barrier = next(item for item in window.model.barriers if item.id != barrier.id)
    assert (pasted_barrier.x1, pasted_barrier.y1) == (15, 22)
    assert (pasted_barrier.x2, pasted_barrier.y2) == (23, 22)
    assert (pasted_barrier.thickness, pasted_barrier.material) == (14, "Brick")
    assert window.canvas.selected_id == pasted_barrier.id
    window._thread_pool.waitForDone(3000)
    window.close()
    app.processEvents()


def test_paste_offset_uses_opposite_direction_or_rejects_too_small_map() -> None:
    _app()
    assert MainWindow._paste_offset(25, 29, 30) == -5
    assert MainWindow._paste_offset(0, 2, 8) == 5
    try:
        MainWindow._paste_offset(1, 3, 5)
    except ValueError as error:
        assert "5 m offset" in str(error)
    else:
        raise AssertionError("Expected map with insufficient offset room to be rejected")


def test_drag_recalculates_live_heatmap_without_mutating_map_until_drop() -> None:
    app = _app()
    window = MainWindow()
    window.model = MapModel(40, 30)
    point = window.model.add_access_point(8, 10, 2.4, 20)
    window.model.add_access_point(32, 20, 5.0, 15)
    window.canvas.set_map(window.model)
    window._recalculate()
    window._thread_pool.waitForDone(3000)
    app.processEvents()

    original_heatmap = window.canvas.heatmap_values.copy()

    window.canvas.drag_element = point
    window.canvas.drag_origin = (point.x, point.y)
    window._queue_live_preview((18, 12))
    QTest.qWait(250)
    window._thread_pool.waitForDone(3000)
    app.processEvents()

    expected = MapModel.from_dict(window.model.to_dict())
    expected.update_access_point(point.id, 18, 12, point.frequency, point.power)
    assert (point.x, point.y) == (8, 10)
    assert not np.array_equal(window.canvas.heatmap_values, original_heatmap)
    assert np.allclose(window.canvas.heatmap_values, expected.signal)

    window._queue_live_preview(None)
    window._thread_pool.waitForDone(3000)
    app.processEvents()
    assert np.allclose(window.canvas.heatmap_values, original_heatmap)
    window.close()
    app.processEvents()


def test_large_map_uses_coarse_heatmap_during_drag_then_full_resolution() -> None:
    app = _app()
    window = MainWindow()
    window._thread_pool.waitForDone(3000)
    app.processEvents()
    window.model = MapModel(500, 500)
    point = window.model.add_access_point(40, 40, 2.4, 20)
    window.model.add_barrier(200, 0, 200, 499, 10, "Brick")
    window.canvas.set_map(window.model)
    window.canvas.drag_element = point
    window.canvas.drag_origin = (point.x, point.y)

    window._queue_live_preview((50, 50))
    window._queue_live_preview((49, 49))
    QTest.qWait(60)
    window._thread_pool.waitForDone(3000)
    app.processEvents()

    assert window.canvas.heatmap_values is not None
    assert window.canvas.heatmap_values.shape == (250, 250)
    assert window.canvas._heatmap_sample_step == 2

    window._queue_live_preview(None)
    window._thread_pool.waitForDone(3000)
    app.processEvents()

    assert window.canvas.heatmap_values is not None
    assert window.canvas.heatmap_values.shape == (500, 500)
    assert window.canvas._heatmap_sample_step == 1
    window.close()
    app.processEvents()
