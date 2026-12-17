"""Browser tests against the real built application (./start.sh)."""
import json
import urllib.request

from playwright.sync_api import Page, expect


def api(url, path, body=None):
    req = urllib.request.Request(
        url + path, data=None if body is None else json.dumps(body).encode(),
        headers={"Content-Type": "application/json"}, method="GET" if body is None else "POST")
    return json.loads(urllib.request.urlopen(req).read())


def test_rooms_table_and_register(page: Page, app_url):
    page.goto(app_url)
    rows = page.get_by_role("row")
    expect(page.get_by_role("cell", name="Huascarán", exact=True)).to_be_visible()
    page.get_by_label("Room ID", exact=True).fill("andes-2")
    page.get_by_label("Name", exact=True).fill("Andes Two")
    page.get_by_label("Capacity", exact=True).fill("6")
    page.get_by_role("button", name="Register room").click()
    expect(page.get_by_role("cell", name="andes-2", exact=True)).to_be_visible()
    expect(page.get_by_role("cell", name="Andes Two", exact=True)).to_be_visible()
    assert rows.count() >= 6


def test_register_duplicate_shows_alert_and_page_stays_usable(page: Page, app_url):
    page.goto(app_url)
    page.get_by_label("Room ID", exact=True).fill("andes")
    page.get_by_label("Name", exact=True).fill("Again")
    page.get_by_label("Capacity", exact=True).fill("3")
    page.get_by_role("button", name="Register room").click()
    expect(page.get_by_role("alert")).to_contain_text("already registered")
    page.get_by_label("Room ID", exact=True).fill("andes-3")
    page.get_by_role("button", name="Register room").click()
    expect(page.get_by_role("cell", name="andes-3", exact=True)).to_be_visible()
    expect(page.get_by_role("alert")).to_have_count(0)


def test_find_book_and_cancel(page: Page, app_url):
    page.goto(app_url)
    page.get_by_label("Date", exact=True).fill("2027-03-15")
    page.get_by_label("Start time").fill("09:00")
    page.get_by_label("End time").fill("10:00")
    page.get_by_label("Attendees").fill("3")
    page.get_by_role("button", name="Find rooms").click()
    expect(page.get_by_role("button", name="Book Titicaca")).to_be_visible()
    expect(page.get_by_role("button", name="Book Andes")).to_have_count(0)
    page.get_by_role("button", name="Book Titicaca").click()
    page.get_by_label("Title").fill("Team lunch")
    page.get_by_role("button", name="Confirm booking").click()
    expect(page.get_by_role("status")).to_contain_text("Booked")

    page.get_by_label("Reservations date").fill("2027-03-15")
    page.get_by_role("button", name="Show reservations").click()
    row = page.get_by_role("row", name="Team lunch")
    expect(row).to_contain_text("active")
    page.get_by_role("button", name="Cancel Team lunch").click()
    expect(row).to_contain_text("cancelled")
    expect(page.get_by_role("button", name="Cancel Team lunch")).to_have_count(0)
    expect(page.get_by_role("button", name="Cancel Weekly sync")).to_be_visible()


def test_empty_states_and_errors(page: Page, app_url):
    page.goto(app_url)
    page.get_by_label("Reservations date").fill("2030-01-01")
    page.get_by_role("button", name="Show reservations").click()
    expect(page.get_by_role("status")).to_contain_text("No reservations")
    page.get_by_label("Date", exact=True).fill("2027-03-15")
    page.get_by_label("Start time").fill("09:00")
    page.get_by_label("End time").fill("10:00")
    page.get_by_label("Attendees").fill("100")
    page.get_by_role("button", name="Find rooms").click()
    expect(page.get_by_role("status")).to_contain_text("No rooms")
    page.get_by_label("Start time").fill("05:00")
    page.get_by_label("Attendees").fill("2")
    page.get_by_role("button", name="Find rooms").click()
    expect(page.get_by_role("alert")).to_contain_text("06:00")
    page.get_by_label("Start time").fill("12:00")
    page.get_by_label("End time").fill("13:00")
    page.get_by_role("button", name="Find rooms").click()
    expect(page.get_by_role("button", name="Book Andes")).to_be_visible()


def test_booking_conflict_error_keeps_form(page: Page, app_url):
    page.goto(app_url)
    page.get_by_label("Date", exact=True).fill("2027-04-01")
    page.get_by_label("Start time").fill("09:00")
    page.get_by_label("End time").fill("10:00")
    page.get_by_label("Attendees").fill("2")
    page.get_by_role("button", name="Find rooms").click()
    page.get_by_role("button", name="Book Atacama").click()
    # Someone else books the room in the meantime.
    api(app_url, "/api/reservations", {"room_id": "atacama", "date": "2027-04-01", "start": "09:30",
                                       "end": "10:30", "title": "Other", "attendees": 1})
    page.get_by_label("Title").fill("Mine")
    page.get_by_role("button", name="Confirm booking").click()
    expect(page.get_by_role("alert")).to_contain_text("overlapping")
    page.get_by_role("button", name="Book Andes").click()
    page.get_by_label("Title").fill("Mine")
    page.get_by_role("button", name="Confirm booking").click()
    expect(page.get_by_role("status")).to_contain_text("Booked")


def test_keyboard_only_booking(page: Page, app_url):
    page.goto(app_url)
    page.get_by_label("Date", exact=True).fill("2027-03-15")
    page.get_by_label("Start time").fill("09:00")
    page.get_by_label("End time").fill("10:00")
    attendees = page.get_by_label("Attendees")
    attendees.fill("2")
    attendees.press("Tab")
    expect(page.get_by_role("button", name="Find rooms")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("button", name="Book Titicaca")).to_be_visible()
    page.get_by_role("button", name="Book Titicaca").focus()
    page.keyboard.press("Enter")
    expect(page.get_by_label("Title")).to_be_focused()
    page.keyboard.type("Kbd meeting")
    page.keyboard.press("Enter")
    expect(page.get_by_role("status")).to_contain_text("Booked")


def test_data_persists_via_api(app_url):
    created = api(app_url, "/api/reservations", {"room_id": "andes", "date": "2027-05-05", "start": "08:00",
                                                 "end": "09:00", "title": "X", "attendees": 1})
    assert api(app_url, "/api/reservations/" + created["id"])["title"] == "X"


def test_room_schedule_table(page: Page, app_url):
    page.goto(app_url)
    page.get_by_label("Schedule room").select_option("atacama")
    page.get_by_role("button", name="Show schedule").click()
    expect(page.get_by_role("row", name="Monday")).to_contain_text("08:00–18:00")
    expect(page.get_by_role("row", name="Saturday")).to_contain_text("Closed")
    page.get_by_label("Schedule room").select_option("titicaca")
    page.get_by_role("button", name="Show schedule").click()
    expect(page.get_by_role("row", name="Monday")).to_contain_text("07:00–12:00, 13:00–19:00")
    page.get_by_label("Schedule room").select_option("andes")
    page.get_by_role("button", name="Show schedule").click()
    expect(page.get_by_role("row", name="Sunday")).to_contain_text("08:00–20:00")


def test_save_exception_and_alert(page: Page, app_url):
    page.goto(app_url)
    page.get_by_label("Schedule room").select_option("andes")
    page.get_by_label("Exception date").fill("2027-06-01")
    page.get_by_label("Exception opening").fill("09:00-12:00, 14:00-18:00")
    page.get_by_role("button", name="Save exception").click()
    expect(page.get_by_role("status")).to_contain_text("Saved")
    assert api(app_url, "/api/rooms/andes/exceptions")["exceptions"][-1] == {
        "date": "2027-06-01", "intervals": [{"start": "09:00", "end": "12:00"}, {"start": "14:00", "end": "18:00"}]}
    page.get_by_label("Exception opening").fill("05:00-09:00")
    page.get_by_role("button", name="Save exception").click()
    expect(page.get_by_role("alert")).to_be_visible()
    page.get_by_label("Exception opening").fill("nonsense")
    page.get_by_role("button", name="Save exception").click()
    expect(page.get_by_role("alert")).to_be_visible()
    # Empty text closes the room for the date.
    page.get_by_label("Exception opening").fill("")
    page.get_by_role("button", name="Save exception").click()
    expect(page.get_by_role("alert")).to_have_count(0)
    assert api(app_url, "/api/rooms/andes/exceptions")["exceptions"][-1]["intervals"] == []
    # Closing a date that has an active reservation is refused.
    page.get_by_label("Exception date").fill("2027-03-15")
    page.get_by_role("button", name="Save exception").click()
    expect(page.get_by_role("alert")).to_be_visible()


def test_reschedule_flow(page: Page, app_url):
    page.goto(app_url)
    page.get_by_label("Reservations date").fill("2027-03-15")
    page.get_by_role("button", name="Show reservations").click()
    page.get_by_role("button", name="Reschedule Weekly sync").click()
    page.get_by_label("New date").fill("2027-03-15")
    page.get_by_label("New start time").fill("10:30")
    page.get_by_label("New end time").fill("11:30")
    page.get_by_role("button", name="Confirm reschedule").click()
    expect(page.get_by_role("alert")).to_contain_text("overlapping")
    page.get_by_label("New start time").fill("16:00")
    page.get_by_label("New end time").fill("17:00")
    page.get_by_role("button", name="Confirm reschedule").click()
    expect(page.get_by_role("status")).to_contain_text("Rescheduled")
    row = page.get_by_role("row", name="Weekly sync")
    expect(row).to_contain_text("16:00")
    expect(row).to_contain_text("17:00")
    assert api(app_url, "/api/reservations/r-001")["start"] == "16:00"
