from playwright.sync_api import Page, expect


def test_registration_form(page: Page):
    page.goto("https://demoqa.com/webtables")

    page.locator('button:has-text("Add")').click()

    registration_form = page.locator(".modal-content")
    assert registration_form.is_visible()

    expect(
        registration_form.locator(".modal-title")
    ).to_have_text("Registration Form")

    page.get_by_placeholder("First Name").fill("Test")
    page.get_by_placeholder("Last Name").fill("QA")
    page.get_by_placeholder("name@example.com").fill(
        "test.qa@example.com"
    )
    page.locator("#age").fill("30")
    page.locator("#salary").fill("1000")
    page.locator("#department").fill("Testing")

    page.locator("#submit").click()


def test_radio_buttons_state(page: Page):
    page.goto("https://demoqa.com/radio-button")

    yes_radio = page.get_by_role("radio", name="Yes")
    impressive_radio = page.get_by_role(
        "radio",
        name="Impressive"
    )
    no_radio = page.get_by_role("radio", name="No")

    expect(no_radio).to_be_disabled()
    expect(yes_radio).to_be_enabled()
    expect(impressive_radio).to_be_enabled()

    page.locator('[for="yesRadio"]').click()

    expect(yes_radio).to_be_checked()
    expect(impressive_radio).not_to_be_checked()


def test_checkbox_visibility(page: Page):
    page.goto("https://demoqa.com/checkbox")

    home = page.get_by_text("Home", exact=True)
    desktop = page.get_by_text("Desktop", exact=True)

    expect(home).to_be_visible()
    expect(desktop).to_be_hidden()

    page.locator(
        '[role="treeitem"][aria-expanded="false"] .rc-tree-switcher'
    ).first.click()

    expect(desktop).to_be_visible()


def test_delayed_element(page: Page):
    page.goto("https://demoqa.com/dynamic-properties")

    delayed_element = page.locator("#visibleAfter")

    assert not delayed_element.is_visible()

    page.wait_for_selector(
        "#visibleAfter",
        state="visible",
        timeout=10000
    )

    expect(delayed_element).to_be_visible()