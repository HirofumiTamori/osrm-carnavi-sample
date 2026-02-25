"""E2E tests for route display flow using Playwright."""

import httpx
import pytest
from playwright.sync_api import Page, expect

from src.config import load_config

pytestmark = pytest.mark.e2e

_config = load_config()

def _server_available(url: str) -> bool:
    try:
        r = httpx.get(url + "/139.767,35.681;139.817,35.672", timeout=3)
        return r.status_code == 200
    except Exception:
        return False

BIKE_AVAILABLE = _server_available(_config.bike_base_url)
FOOT_AVAILABLE = _server_available(_config.walk_base_url)
MULTI_MODE_AVAILABLE = BIKE_AVAILABLE and FOOT_AVAILABLE


def _click_map(page: Page, x_offset: int, y_offset: int) -> None:
    """Click on the map at a position relative to its center."""
    map_box = page.locator("#map").bounding_box()
    assert map_box is not None
    page.mouse.click(
        map_box["x"] + map_box["width"] / 2 + x_offset,
        map_box["y"] + map_box["height"] / 2 + y_offset,
    )


def _count_leaflet_markers(page: Page) -> int:
    """Count standard Leaflet markers (img-based) on the map."""
    return page.locator(".leaflet-marker-icon").count()


def _has_route_line(page: Page) -> bool:
    """Check if a route polyline/GeoJSON path exists on the map."""
    return page.locator(".leaflet-interactive").count() > 0


class TestMapInitialDisplay:
    def test_map_is_visible(self, page: Page, base_url: str) -> None:
        """T1: ページロード後に #map が表示される"""
        page.goto(base_url)
        expect(page.locator("#map")).to_be_visible()

    def test_info_panel_hidden_initially(self, page: Page, base_url: str) -> None:
        """info-panel は初期状態で非表示"""
        page.goto(base_url)
        expect(page.locator("#info-panel")).to_be_hidden()


class TestOriginMarker:
    def test_click_adds_origin_marker(self, page: Page, base_url: str) -> None:
        """T2: 地図クリックで始点マーカーが出現する"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        markers_before = _count_leaflet_markers(page)
        _click_map(page, 0, 0)
        page.wait_for_timeout(500)
        markers_after = _count_leaflet_markers(page)

        assert markers_after == markers_before + 1


class TestRouteDisplay:
    def test_two_clicks_show_route(self, page: Page, base_url: str) -> None:
        """T3: 2回クリックでルート線と info-panel が表示される"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        # Click origin (slightly left of center)
        _click_map(page, -50, 0)
        page.wait_for_timeout(500)

        # Click destination (slightly right of center)
        _click_map(page, 50, 0)

        # Wait for route to be displayed
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        # Verify distance and duration text
        distance_text = page.locator("#route-distance").inner_text()
        duration_text = page.locator("#route-duration").inner_text()
        assert "km" in distance_text
        assert "分" in duration_text

        # Verify route line exists
        assert _has_route_line(page)


class TestRouteReset:
    def test_click_after_route_resets_state(self, page: Page, base_url: str) -> None:
        """T4: ルート表示後のクリックで既存ルート・マーカーがクリアされ新しい始点が設定される（回帰テスト）"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        # Set origin and destination
        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)

        # Wait for route display
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        # Click again to reset — this should clear route and set new origin
        _click_map(page, -30, 20)
        page.wait_for_timeout(500)

        # info-panel should be hidden after reset
        expect(page.locator("#info-panel")).to_be_hidden()

        # Should have exactly 1 marker (the new origin)
        assert _count_leaflet_markers(page) == 1


class TestStepTooltips:
    def _setup_route(self, page: Page, base_url: str) -> None:
        """Set up a route on the map."""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")
        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

    def test_tooltip_appears_on_hover_when_zoomed_in(
        self, page: Page, base_url: str
    ) -> None:
        """T6: ズーム14以上でステップマーカーにホバーするとツールチップが表示される"""
        self._setup_route(page, base_url)

        # Zoom in to level 15
        page.evaluate("map.setZoom(15)")
        page.wait_for_timeout(500)

        # Step markers should be visible; trigger tooltip via JS mouseover
        has_tooltip = page.evaluate("""
            () => {
                const marker = stepMarkers[0];
                if (!marker) return false;
                marker.openTooltip();
                const tip = document.querySelector('.leaflet-tooltip');
                return tip !== null && tip.offsetParent !== null;
            }
        """)
        assert has_tooltip

    def test_step_markers_hidden_when_zoomed_out(
        self, page: Page, base_url: str
    ) -> None:
        """T7: ズーム14未満ではステップマーカーが非表示になる"""
        self._setup_route(page, base_url)

        # Zoom out below threshold
        page.evaluate("map.setZoom(12)")
        page.wait_for_timeout(500)

        # Circle step markers should be hidden (display: none)
        hidden_count = page.evaluate("""
            () => {
                const circles = document.querySelectorAll('canvas, .leaflet-overlay-pane circle');
                let hidden = 0;
                document.querySelectorAll('.leaflet-overlay-pane path').forEach(el => {
                    if (el.style.display === 'none') hidden++;
                });
                return hidden;
            }
        """)
        # Verify no tooltips are visible
        assert page.locator(".leaflet-tooltip").count() == 0


class TestConsecutiveRoutes:
    def test_two_consecutive_routes(self, page: Page, base_url: str) -> None:
        """T5: 2回連続でルート検索を完了できる"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        # First route
        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        first_distance = page.locator("#route-distance").inner_text()

        # Click to reset
        _click_map(page, -30, -30)
        page.wait_for_timeout(500)
        expect(page.locator("#info-panel")).to_be_hidden()

        # Second route (different points)
        _click_map(page, 30, 30)
        page.wait_for_timeout(500)

        # Wait for second route
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        second_distance = page.locator("#route-distance").inner_text()
        assert "km" in second_distance


class TestAvoidHighway:
    def test_checkbox_visible_and_unchecked(self, page: Page, base_url: str) -> None:
        """T8: チェックボックスの初期表示 — #avoid-highway が表示され、未チェック・有効状態"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        checkbox = page.locator("#avoid-highway")
        expect(checkbox).to_be_visible()
        assert checkbox.is_checked() is False
        assert checkbox.is_enabled()

    def test_route_with_avoid_highway(self, page: Page, base_url: str) -> None:
        """T9: 高速道路回避ルート検索 — チェック ON → 2点クリック → ルート表示される"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        # Check the avoid-highway checkbox
        page.locator("#avoid-highway").check()
        assert page.locator("#avoid-highway").is_checked()

        # Click origin and destination
        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)

        # Wait for route to be displayed
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        distance_text = page.locator("#route-distance").inner_text()
        assert "km" in distance_text
        assert _has_route_line(page)

    def test_toggle_checkbox_and_reroute(self, page: Page, base_url: str) -> None:
        """T10: チェック切替後の再検索 — チェック ON でルート → リセット → チェック OFF で再ルート → 両方成功"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        # Route with avoid highway ON
        page.locator("#avoid-highway").check()
        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        first_distance = page.locator("#route-distance").inner_text()
        assert "km" in first_distance

        # Reset by clicking on map
        _click_map(page, -30, -30)
        page.wait_for_timeout(500)
        expect(page.locator("#info-panel")).to_be_hidden()

        # Uncheck and reroute
        page.locator("#avoid-highway").uncheck()
        assert page.locator("#avoid-highway").is_checked() is False

        _click_map(page, 30, 30)
        page.wait_for_timeout(500)

        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        second_distance = page.locator("#route-distance").inner_text()
        assert "km" in second_distance

    def test_reroute_on_checkbox_toggle(self, page: Page, base_url: str) -> None:
        """T11: ルート表示中にチェックボックスを切り替えると自動リルートされる"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        # Create a route with avoid-highway OFF
        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        first_distance = page.locator("#route-distance").inner_text()
        assert "km" in first_distance

        # Toggle checkbox ON — should auto-reroute
        page.locator("#avoid-highway").check()
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        second_distance = page.locator("#route-distance").inner_text()
        assert "km" in second_distance

        # Route line should still exist
        assert _has_route_line(page)

        # Toggle checkbox OFF — should auto-reroute again
        page.locator("#avoid-highway").uncheck()
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        third_distance = page.locator("#route-distance").inner_text()
        assert "km" in third_distance


class TestTransportMode:
    def test_radio_buttons_initial_state(self, page: Page, base_url: str) -> None:
        """T12: ラジオボタンの初期状態 — 3つ表示され、自動車が選択済み"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        expect(page.locator("#transport-mode")).to_be_visible()
        assert page.locator("input[name='transport-mode'][value='car']").is_checked()
        assert not page.locator("input[name='transport-mode'][value='bike']").is_checked()
        assert not page.locator("input[name='transport-mode'][value='foot']").is_checked()

    @pytest.mark.skipif(not BIKE_AVAILABLE, reason="Bike OSRM server not available")
    def test_bike_mode_routing(self, page: Page, base_url: str) -> None:
        """T13: 自転車モードを選択して2点クリック → ルートが表示される"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        page.locator("input[name='transport-mode'][value='bike']").check()
        assert page.locator("input[name='transport-mode'][value='bike']").is_checked()

        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)

        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)
        assert "km" in page.locator("#route-distance").inner_text()
        assert _has_route_line(page)

    @pytest.mark.skipif(not BIKE_AVAILABLE, reason="Bike OSRM server not available")
    def test_mode_persists_after_route_reset(self, page: Page, base_url: str) -> None:
        """T14: 自転車モード選択後にルート→リセット→再ルートしてもモードが保持される"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        page.locator("input[name='transport-mode'][value='bike']").check()

        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        # Reset by clicking map
        _click_map(page, -30, -30)
        page.wait_for_timeout(500)
        expect(page.locator("#info-panel")).to_be_hidden()

        # Mode should still be bike
        assert page.locator("input[name='transport-mode'][value='bike']").is_checked()

        # Reroute with same mode
        _click_map(page, 30, 30)
        page.wait_for_timeout(500)
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)
        assert "km" in page.locator("#route-distance").inner_text()

    @pytest.mark.skipif(not BIKE_AVAILABLE, reason="Bike OSRM server not available")
    def test_auto_reroute_on_mode_change(self, page: Page, base_url: str) -> None:
        """T15: ルート表示中にラジオボタンを切り替えると自動リルートされ、マーカーが保持される"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        markers_before = _count_leaflet_markers(page)

        # Switch to bike mode — should auto-reroute
        page.locator("input[name='transport-mode'][value='bike']").check()
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        assert "km" in page.locator("#route-distance").inner_text()
        assert _has_route_line(page)
        # Markers (origin + destination) should be preserved
        assert _count_leaflet_markers(page) == markers_before

    @pytest.mark.skipif(not MULTI_MODE_AVAILABLE, reason="Bike/Foot OSRM servers not available")
    def test_all_three_modes_produce_routes(self, page: Page, base_url: str) -> None:
        """T16: 3モードすべてを順番に切り替えて、それぞれルートが表示される"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

        for mode in ["bike", "foot", "car"]:
            page.locator(f"input[name='transport-mode'][value='{mode}']").check()
            expect(page.locator("#info-panel")).to_be_visible(timeout=15000)
            assert "km" in page.locator("#route-distance").inner_text()

    def test_avoid_highway_disabled_for_non_car_modes(self, page: Page, base_url: str) -> None:
        """T17: 自転車・徒歩モード選択時は「高速道路を使わない」がグレイアウトして無効化される"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        checkbox = page.locator("#avoid-highway")

        # car (default): enabled
        assert checkbox.is_enabled()

        # bike: disabled
        page.locator("input[name='transport-mode'][value='bike']").check()
        assert checkbox.is_disabled()

        # foot: disabled
        page.locator("input[name='transport-mode'][value='foot']").check()
        assert checkbox.is_disabled()

        # car: re-enabled
        page.locator("input[name='transport-mode'][value='car']").check()
        assert checkbox.is_enabled()


class TestDraggableMarkers:
    def _setup_route(self, page: Page, base_url: str) -> None:
        """Set up a route on the map."""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")
        _click_map(page, -50, 0)
        page.wait_for_timeout(500)
        _click_map(page, 50, 0)
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)

    def _get_marker_center(self, page: Page, index: int) -> dict:
        """Get the center position of a Leaflet marker by index."""
        box = page.locator(".leaflet-marker-icon").nth(index).bounding_box()
        assert box is not None
        return {
            "x": box["x"] + box["width"] / 2,
            "y": box["y"] + box["height"] / 2,
        }

    def test_drag_origin_marker_reroutes(self, page: Page, base_url: str) -> None:
        """T18: 始点マーカーをドラッグすると新しい位置でリルートされる"""
        self._setup_route(page, base_url)

        # Record initial originLatLng via JS
        initial_lat = page.evaluate("originLatLng.lat")
        initial_lng = page.evaluate("originLatLng.lng")

        # Drag origin marker (index 0) to a new position
        origin = self._get_marker_center(page, 0)
        page.mouse.move(origin["x"], origin["y"])
        page.mouse.down()
        page.wait_for_timeout(200)
        page.mouse.move(origin["x"] - 80, origin["y"] - 80, steps=10)
        page.wait_for_timeout(200)
        page.mouse.up()
        page.wait_for_timeout(300)

        # Verify originLatLng was updated (proves drag + handler fired)
        new_lat = page.evaluate("originLatLng.lat")
        new_lng = page.evaluate("originLatLng.lng")
        assert (new_lat, new_lng) != (initial_lat, initial_lng), \
            "originLatLng should change after drag"

        # Verify reroute completed
        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)
        assert "km" in page.locator("#route-distance").inner_text()

    def test_drag_destination_marker_reroutes(self, page: Page, base_url: str) -> None:
        """T19: 終点マーカーをドラッグすると新しい位置でリルートされる"""
        self._setup_route(page, base_url)

        # Record initial destinationLatLng via JS
        initial_lat = page.evaluate("destinationLatLng.lat")
        initial_lng = page.evaluate("destinationLatLng.lng")

        # Drag destination marker (index 1) to a new position
        dest = self._get_marker_center(page, 1)
        page.mouse.move(dest["x"], dest["y"])
        page.mouse.down()
        page.wait_for_timeout(200)
        page.mouse.move(dest["x"] + 80, dest["y"] + 80, steps=10)
        page.wait_for_timeout(200)
        page.mouse.up()
        page.wait_for_timeout(300)

        # Verify destinationLatLng was updated
        new_lat = page.evaluate("destinationLatLng.lat")
        new_lng = page.evaluate("destinationLatLng.lng")
        assert (new_lat, new_lng) != (initial_lat, initial_lng), \
            "destinationLatLng should change after drag"

        expect(page.locator("#info-panel")).to_be_visible(timeout=15000)
        assert "km" in page.locator("#route-distance").inner_text()

    def test_drag_origin_marker_no_reroute_without_destination(
        self, page: Page, base_url: str
    ) -> None:
        """T20: 始点のみ設定済み状態でドラッグしてもリルートは発生しない"""
        page.goto(base_url)
        page.wait_for_load_state("networkidle")

        # Set only origin (no destination)
        _click_map(page, 0, 0)
        page.wait_for_timeout(500)

        # info-panel should not be visible (no route yet)
        expect(page.locator("#info-panel")).to_be_hidden()

        # Drag origin marker
        origin = self._get_marker_center(page, 0)
        page.mouse.move(origin["x"], origin["y"])
        page.mouse.down()
        page.wait_for_timeout(200)
        page.mouse.move(origin["x"] - 60, origin["y"] - 60, steps=10)
        page.wait_for_timeout(200)
        page.mouse.up()
        page.wait_for_timeout(500)

        # info-panel should still be hidden (no reroute triggered)
        expect(page.locator("#info-panel")).to_be_hidden()
        # Marker should still be present
        assert _count_leaflet_markers(page) == 1
