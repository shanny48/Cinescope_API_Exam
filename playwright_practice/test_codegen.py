from playwright.sync_api import Page, expect


def test_codegen(page: Page):
    page.goto("https://demoqa.com/")

    page.get_by_role("link", name="Elements").click()

    page.get_by_role("link", name="Text Box").click()

    page.get_by_role(
        "textbox",
        name="Full Name"
    ).fill("Shany Tai")

    page.get_by_role(
        "textbox",
        name="name@example.com"
    ).fill("nikolaevdmitriy@mail.ru")

    page.get_by_role(
        "textbox",
        name="Current Address"
    ).fill("45/2 Moo 5, Lom Yen, Coconut Lane, Hin Kong, Ko Pha-ngan, Surat Thani 84280")

    page.locator("#permanentAddress").fill(
        "45/2 Moo 5, Lom Yen, Coconut Lane, Hin Kong, Ko Pha-ngan, Surat Thani 84280"
    )

    page.get_by_role(
        "button",
        name="Submit"
    ).click()

    expect(
        page.locator("#name")
    ).to_contain_text("Name:Shany Tai")