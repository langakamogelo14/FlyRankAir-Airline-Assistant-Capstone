import flet as ft
from frontend import api_client


def main(page: ft.Page):
    page.title = "FlyRankAir"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20

    status_text = ft.Text("", color=ft.Colors.BLUE_700)
    user_label = ft.Text("", size=12, color=ft.Colors.GREY_700)
    flights_col = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO)
    trips_col = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO)
    analytics_col = ft.Column(spacing=6)
    node_output = ft.Text("", size=12, color=ft.Colors.GREY_700)

    referral_title = ft.Text("", weight=ft.FontWeight.BOLD, size=14)
    referral_body = ft.Text("", size=13)
    referral_card = ft.Card(
        visible=False,
        content=ft.Container(
            padding=12,
            content=ft.Column(spacing=4, controls=[referral_title, referral_body]),
        ),
    )

    def load_flights():
        flights_col.controls.clear()
        for f in api_client.get_flights():
            fid = f["id"]

            def _book(e, flight_id=fid):
                try:
                    res = api_client.book_flight(flight_id, "ECONOMY")
                    status_text.value = f"Booked #{res['id']} (ECONOMY)"
                    load_trips()
                except Exception as ex:
                    status_text.value = f"Booking failed: {ex}"
                page.update()

            flights_col.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=12,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Text(
                                    f"{f['flight_number']}  {f['origin']} → {f['destination']}  |  R{f['economy_fare']}"
                                ),
                                ft.Button("Book", on_click=_book),
                            ],
                        ),
                    )
                )
            )
        page.update()

    def load_trips():
        trips_col.controls.clear()
        for b in api_client.get_bookings():
            bid = b["id"]
            fee_label = ft.Text("", size=12, color=ft.Colors.RED_700)

            def _upgrade(e, booking_id=bid):
                try:
                    res = api_client.upgrade_booking(booking_id)
                    status_text.value = (
                        f"Upgraded #{booking_id} to {res['cabin_class']} (+R{res['upgrade_cost']})"
                    )
                except Exception as ex:
                    status_text.value = f"Upgrade unavailable: {ex}"
                load_trips()
                page.update()

            def _preview_cancel(e, booking_id=bid, lbl=fee_label):
                p = api_client.preview_cancel(booking_id)
                lbl.value = (
                    f"Fee: {int(p['fee_rate'] * 100)}% (R{p['cancellation_fee']}) "
                    f"| Refund: R{p['refund_amount']}"
                )
                page.update()

            def _confirm_cancel(e, booking_id=bid):
                res = api_client.cancel_booking(booking_id)
                status_text.value = f"Cancelled #{booking_id} | Refund R{res['refund_amount']}"
                load_trips()
                page.update()

            actions = []
            if b["status"] == "CONFIRMED":
                actions = [
                    ft.TextButton("Upgrade", on_click=_upgrade),
                    ft.TextButton("Fee?", on_click=_preview_cancel),
                    ft.Button("Cancel", on_click=_confirm_cancel),
                ]

            trips_col.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=12,
                        content=ft.Column(
                            controls=[
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Text(
                                            f"#{bid} {b['flight_number']} {b['origin']}→{b['destination']} "
                                            f"| {b['cabin_class']} | {b['status']}"
                                        ),
                                        ft.Row(controls=actions),
                                    ],
                                ),
                                fee_label,
                            ]
                        ),
                    )
                )
            )
        if not trips_col.controls:
            trips_col.controls.append(
                ft.Text(
                    "No trips yet. Book a flight from the Book tab.",
                    color=ft.Colors.GREY_600,
                )
            )
        page.update()

    def load_analytics():
        analytics_col.controls.clear()
        data = api_client.get_analytics()
        for row in data["by_category"]:
            analytics_col.controls.append(ft.Text(f"• {row['category']}: {row['count']}"))
        page.update()

    msg_box = ft.TextField(
        label="Describe your concern or complaint", multiline=True, min_lines=2
    )

    def _submit_ticket(e):
        if not msg_box.value or len(msg_box.value.strip()) < 5:
            status_text.value = "Please enter at least 5 characters."
            page.update()
            return
        try:
            res = api_client.submit_ticket(msg_box.value.strip())
            msg_box.value = ""
            node_output.value = " → ".join(res["node_path"])
            status_text.value = f"Ticket #{res['id']} → {res['category']} ({res['urgency']})"

            ref = res.get("referral", {})
            if ref:
                referral_title.value = f"Referred to: {ref['department']}"
                referral_body.value = (
                    f"{ref['referral_message']}\n"
                    f"Email: {ref['email']}  |  Phone: {ref['phone']}\n"
                    f"Hours: {ref['hours']}"
                )
                referral_card.visible = True

            load_analytics()
        except Exception as ex:
            status_text.value = f"Ticket submission failed: {ex}"
        page.update()

    def show_app():
        page.controls.clear()
        email = api_client.get_user_email() or "demo-passenger"
        user_label.value = f"Signed in as {email}"

        def _logout(e):
            api_client.sign_out()
            show_login()

        header_actions = []
        if api_client.auth_enabled():
            header_actions.append(ft.TextButton("Sign Out", on_click=_logout))

        tabs = ft.Tabs(
            length=3,
            expand=True,
            content=ft.Column(
                expand=True,
                controls=[
                    ft.TabBar(
                        tabs=[
                            ft.Tab(label="Book"),
                            ft.Tab(label="My Trips"),
                            ft.Tab(label="Support"),
                        ]
                    ),
                    ft.TabBarView(
                        expand=True,
                        controls=[
                            ft.Container(padding=10, content=flights_col),
                            ft.Container(padding=10, content=trips_col),
                            ft.Container(
                                padding=10,
                                content=ft.Column(
                                    scroll=ft.ScrollMode.AUTO,
                                    controls=[
                                        msg_box,
                                        ft.Button("Submit", on_click=_submit_ticket),
                                        referral_card,
                                        node_output,
                                        ft.Divider(),
                                        ft.Text(
                                            "Complaints by Category",
                                            weight=ft.FontWeight.BOLD,
                                        ),
                                        analytics_col,
                                    ],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
        )

        page.add(
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text("FlyRankAir Airline Assistance", size=22, weight=ft.FontWeight.BOLD),
                            user_label,
                        ],
                    ),
                    ft.Row(controls=header_actions),
                ],
            ),
            status_text,
            tabs,
        )
        load_flights()
        load_trips()
        load_analytics()

    def show_login():
        page.controls.clear()
        auth_status = ft.Text("", color=ft.Colors.RED_700)
        email_box = ft.TextField(label="Email", width=360)
        password_box = ft.TextField(
            label="Password", password=True, can_reveal_password=True, width=360
        )

        def _do_sign_in(e):
            if not email_box.value or not password_box.value:
                auth_status.value = "Enter your email and password."
                page.update()
                return
            try:
                api_client.sign_in(email_box.value.strip(), password_box.value)
                status_text.value = ""
                show_app()
            except Exception as ex:
                auth_status.value = f"Sign in failed: {ex}"
                page.update()

        def _do_sign_up(e):
            if not email_box.value or not password_box.value:
                auth_status.value = "Enter an email and password to create an account."
                page.update()
                return
            try:
                res = api_client.sign_up(email_box.value.strip(), password_box.value)
                if res.get("access_token"):
                    status_text.value = "Account created and signed in."
                    show_app()
                else:
                    auth_status.color = ft.Colors.GREEN_700
                    auth_status.value = "Account created. Check your email to confirm, then sign in."
                    page.update()
            except Exception as ex:
                auth_status.color = ft.Colors.RED_700
                auth_status.value = f"Sign up failed: {ex}"
                page.update()

        page.add(
            ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER,
                content=ft.Card(
                    content=ft.Container(
                        padding=28,
                        width=420,
                        content=ft.Column(
                            tight=True,
                            spacing=14,
                            controls=[
                                ft.Text("FlyRankAir Airline Assistance", size=24, weight=ft.FontWeight.BOLD),
                                ft.Text(
                                    "Sign in with your Supabase account to continue.",
                                    color=ft.Colors.GREY_700,
                                ),
                                email_box,
                                password_box,
                                ft.Row(
                                    spacing=10,
                                    controls=[
                                        ft.Button("Sign In", on_click=_do_sign_in),
                                        ft.TextButton("Create Account", on_click=_do_sign_up),
                                    ],
                                ),
                                auth_status,
                            ],
                        ),
                    )
                ),
            )
        )
        page.update()

    if api_client.auth_enabled():
        show_login()
    else:
        show_app()


if __name__ == "__main__":
    ft.run(main)