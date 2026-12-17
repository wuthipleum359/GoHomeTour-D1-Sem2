from fasthtml.common import *
from Back_end import *

app, rt = fast_app()

@dataclass
class Passenger:
    name : str
    tel : str
    email : str

@rt("/")
def home():
    member_name = member.name if member else 'Guest'

    return Container(
        Head(
            Title("Home Page"),
        ),
        Body(
            Header(
                Div(
                    Img(src="https://i.ibb.co/tT5dG3d4/image.png", alt="Logo", style="width: 100px; height: auto; margin-right: 20px;"),
                    Nav(
                        A("Home", href="/"),
                        A("Buy Ticket", hx_get="/buy_ticket", hx_target="#menu"),
                        A("Ticket History", hx_get="/ticket_history", hx_target="#menu"),
                        A("Manage Booking", hx_get="/manage_booking", hx_target="#menu"),
                        A("Login", href="/login")if member == None else A("Logout", href="/login"),
                        Div(member_name),
                    )
                )
            )
        ),
        Div(id = "menu")
    )

@rt("/register")
def get():
    return Container(
        H1("Register"),
        Form(
            Label("Name:", Input(type="text", id="name", placeholder="Enter your name")),
            Label("Email:", Input(type="email", id="email", placeholder="Enter your email")),
            Label("Citizen_id:", Input(type="text", id="citizen_id", placeholder="Enter your citizen ID")),
            Label("Password:", Input(type="password", id="password", placeholder="")),
            Label("Confirm Password:", Input(type="password", id="confirm_password", placeholder="")),
            Button("Submit", type="submit", _class="submit-button"),
            Button("Login", type="button", onclick="window.location.href='/login'", _class="login-button"),
            method="post",
            action="/submit"
        ),
        Div(
            Button("Home Page", type="button", _class="register-button", onclick="window.location.href='/'"),
        ),
    )

@rt("/submit", methods=["POST"])
def post(name: str, email: str, citizen_id: str, password: str, confirm_password: str):
    if password != confirm_password:
        return Container(
            Head(Title("Registration Failed")),
            Body(
                H1("Registration Failed"),
                P("Passwords do not match. Please try again."),
                Button("Go back to registration", type="button", onclick="window.location.href='/'")
            )
        )
    
    new_member = Member(email=email, password=password, name=name, citizen_id=citizen_id, user_id=f"M{len(system._System__user_list)+1}")
    system.add_user_list(new_member)

    return Container(
        Head(Title("Registration Successful")),
        Body(
            H1("Registration Successful!"),
            P(f"Welcome {name}! You have registered successfully."),
            Button("Go to Login", type="button", onclick="window.location.href='/login'")
        )
    )

@rt('/login')
def login():
    global member
    member = None
    return Container(
        Head(
            Title('Login Page'),
        ),
        Body(
            Div(
                Div(
                    H2('Login'),
                    Form(
                        Label("Email:", Input(id="username", type="text", placeholder="Username")),
                        Label("Password:", Input(id="password", type="password", placeholder="Password")),
                        Button("Login", type="submit"),
                        _action="/check_login",
                        _method="post"
                    ),
                    P(id='error-msg'),
                    Button("Register", type="button", _class="register-button", onclick="window.location.href='/register'"),  
                    _class='login-box'
                )
            ),
            Div(
                Button("Home Page", type="button", _class="register-button", onclick="window.location.href='/'"),
            ),
        )
    )

@rt("/check_login", methods=["POST"])
def check_login(username: str, password: str):
    global member
    global manager
    global driver
    user = None

    for u in system._System__user_list:
        if isinstance(u, User) and u.email == username and u.password == password:
            user = u
            break

    if isinstance(user, Member):
        member = user
        return Container(
            Head(Title("Login Successful")),
            Body(
                H1("Login Successful!"),
                P(f"Welcome back, {member.name}!"),
                Button("Go to home", type="button", onclick="window.location.href='/'"),
            )
        )
    if isinstance(user, Manager):
        manager = user
        return Container(
            Head(Title("Login Successful")),
            Body(
                H1("Login Successful!"),
                P(f"Welcome back, Admin : {manager.name}!"),
                Button("Go to home", type="button", onclick="window.location.href='/home_manager'"),
            )
        )
    if isinstance(user, Driver):
        driver = user
        return Container(
            Head(Title("Login Successful")),
            Body(
                H1("Login Successful!"),
                P(f"Welcome back, Driver : {driver.name}!"),
                Button("Go to home", type="button", onclick="window.location.href='/home_driver'"),
            )
        )
    else:
        return Container(
            Head(Title("Login Failed")),
            Body(
                H1("Login Failed"),
                P("Invalid email or password."),
                Button("Go back to login", type="button", onclick="window.location.href='/login'"),
            )
        )
########################################################### 
#user
@rt('/buy_ticket')
def find_travel():
    return Container(
        Body(
            Div(
                H1("Find Travel Route"),
                Form(
                    Label("Origin Station:"),
                    Select(name="origin", hx_get="/update_destinations", hx_target="#destination-select")(
                        Option("-- Select --", value="", selected=True),
                        *[Option(station.station_name, value=station.station_name) for station in system.station_list]
                    ),
                    Label("Destination Station:"),
                    Div(id="destination-select")(
                        Select(name="destination")(Option("-- Select --", value="", selected=True))
                    ),
                    Button(type="submit")("Find"),
                    method='GET', 
                    action='/find_travel',
                ),
                Form(
                    Button(type="submit")("Home Page"),
                    method='GET', 
                    action='/',
                )
            )
        )
    )

@rt('/update_destinations')
def update_destinations(origin: str):
    available_stations = [station for station in system.station_list if station.station_name != origin]
    return Select(name="destination")(
        Option("-- Select --", value="", selected=True),
        *[Option(station.station_name, value=station.station_name) for station in available_stations]
    )

@rt('/find_travel')
def find_travel(origin: str, destination: str, selected_date: str = ''):
    global origin_station
    global destination_station
    origin_station = origin
    destination_station = destination
    available_dates = system.get_all_unique_dates()

    if selected_date == "All Dates":
        selected_date = ''

    return Container(
        Body(
            H2("Select Date"),
            Form(method="GET", action="/find_travel")(
                Input(type="hidden", name="origin", value=origin),
                Input(type="hidden", name="destination", value=destination),
                Label("Choose a date:"),
                Select(name="selected_date", hx_get="/update_travel_results", hx_target="#travel-results")(
                    Option("All Dates", value="", selected=selected_date == ''),
                    *[Option(date, value=date, selected=(date == selected_date)) for date in available_dates]
                ),
                Button(type="submit")("Find")
            ),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/"
            ),
            Div(id="travel-results")(
                update_travel_results(origin, destination, selected_date)
            )
        
        )
    )

@rt('/update_travel_results')
def update_travel_results(origin: str, destination: str, selected_date: str = ''):
    matching_travels = system.find_matching_travels(origin, destination, selected_date)

    if not matching_travels:
        return P("No matching travels found.")

    return Container(
        *[
            Card(
                Div(
                    P(f"Date: {travel.date}"),
                    P(f"Bus ID: {travel.bus.bus_id}")
                ),
                Div(
                    P(f"Time: {travel.schedule.time}"),
                    P(f"Location: {travel.bus.bus_location}")
                ),
                P(f"Driver: {travel.driver.name}"),
                P(f"Route: {'-'.join([station.station_name for station in travel.schedule.route.station_list])}"),
                A(
                    Button("View Details"),
                    href=f"/confirm_travel?travelling={id(travel)}"
                ),
                
            ) for travel in matching_travels if travel.driver  
        ]
    )

@rt('/confirm_travel')
def confirm_travel(travelling: str):
    global travelling_gb
    travel = next((t for t in system.travelling_list if id(t) == int(travelling)), None)

    if travel.search_available_seat_list() == []:
        return Container(
            H2("Sorry this travel is full"),
            Form(
                Button("Choose another travel", type = "submit"),
                action = "/buy_ticket"
            )
        )
    travelling_gb = travel

    if not travel:
        return Html(Body(H2("Travel Not Found"), P("Invalid Travel ID."), A("Go Back", href="/")))

    return Container(
        Body(
            Div(
                H1("Confirm Your Travel"),
                P(f"Date: {travel.date}"),
                P(f"Time: {travel.schedule.time}"),
                P(f"Route: {travel.schedule.route.route_name}"),
                P(f"Bus: {travel.bus.bus_id}"),
                P(f"Driver: {travel.driver.name}"),
                P(f"Route: {'-'.join([station.station_name for station in travel.schedule.route.station_list])}"),
                Form(method="POST", action="/process_confirmation")(
                    Input(type="hidden", name="travelling", value=travelling),
                    Button(type="submit")("Confirm Travel")
                ),
                A(Button("Go Back"), href="/")
            )
        )
    )

@rt('/process_confirmation', methods='POST')
def process_confirmation(travelling: str):
    travel = next((t for t in system.travelling_list if id(t) == int(travelling)), None)

    if not travel:
        return Html(Body(H2("Travel Not Found"), P("Invalid Travel ID."), A("Go Back", href="/")))

    if member is None:
        return Container(
            Head(Title("Home Page")),
            Body(
                H1("You are not logged in."),
                Button("Go to Login", type="button", onclick="window.location.href='/login'")
            )
        )
    
    return Container(
        Body(
            H1("Travel Successfully Confirmed!"),
            P(f"Your travel on {travel.date} at {travel.schedule.time} is confirmed."),
            P(f"Bus: {travel.bus.bus_id}"),
            P(f"Driver: {travel.driver.name}"),
            P(f"Route: {'-'.join([station.station_name for station in travel.schedule.route.station_list])}"),
            A(Button("Book"), href="/passenger_info")
        )
    )
##########################################################
@rt("/passenger_info", methods = "get")
def get():
    return Container(
        H1("Enter Passenger Info"),
        Form(
            Label("Amount", Input(Type = "number", id = "amount", min = 1, max = 4, placeholder = "Enter ticket amount.(1-4)", required = True)),
            Button("Enter", hx_post="/generate_forms", hx_target="#passenger-forms", hx_swap="innerHTML")
        ),
        Div(id="passenger-forms")
    )

@rt("/generate_forms", methods="post")
def generate_forms(amount: int = Form(...)):
    
    seat_left = len(travelling_gb.search_available_seat_list())
    if seat_left < amount:
            return Container(
                H2(f"Sorry there only {seat_left} seat(s) left"),
                Form(
                    Button("Choose another travel", type = "submit"),
                    action = "/buy_ticket"
                )
            )
    if amount < 1 or amount > 4:
        return Div(
            P("*Error. Check your amount and try again*"),
        )
    global ticket_amount
    ticket_amount = amount
    return Form(
        *[
            Card(
                H3(f"Passenger {i}"),
                Label("Name:", Input(Type="text", name=f"name{i}", required=True)),
                Label("Tel:", Input(Type="text", name=f"tel{i}", required=True)),
                Label("Email:", Input(Type="email", name=f"email{i}", required=True))
            ) for i in range(1, amount + 1)
        ],
        Button("Save", type="submit"),
        method = "post",
        action = "/save_passenger_info"  
    )

@rt("/save_passenger_info", methods = "post")
def post(
    name1: str = Form(...), tel1: str = Form(...), email1: str = Form(...),
    name2: str = Form(None), tel2: str = Form(None), email2: str = Form(None),
    name3: str = Form(None), tel3: str = Form(None), email3: str = Form(None),
    name4: str = Form(None), tel4: str = Form(None), email4: str = Form(None),
):
    passenger_data = [
        (name1, tel1, email1),
        (name2, tel2, email2),
        (name3, tel3, email3),
        (name4, tel4, email4),
    ]
    
    for name, tel, email in passenger_data:
        if name and tel and email:
            passenger_info.append(Passenger(name, tel, email))
    return RedirectResponse(url="/seat", status_code=303)

@rt("/seat")
def get():
    seat_list = travelling_gb.search_available_seat_list()

    available_seat = [i for i in seat_list if i not in selected_seat]
    
    if  passenger_index>= ticket_amount:
        return RedirectResponse(url = "/book", status_code = 303)
    
    return Container(
        H1("Seleat Seat"),
        Img(src = "https://i.ibb.co/SD22X6MX/bus-seat.png"),
        Form(
            H3(f"Passenger Number : {passenger_index+1}"),
            Label("Available seat ID", Select(name = "seat_id")(Option(seat, value = seat) for seat in available_seat)),
            Button("Select", type = "submit"),
            method = "post",
            action = "/save_seat"
        )
    )

@rt("/save_seat")
def post(seat_id: str):
    selected_seat.append(seat_id)
    global passenger_index
    passenger_index += 1
    return RedirectResponse(url = "/seat", status_code = 303)

@rt("/book", methods = "get")
def get():
    price = member.book(ticket_amount, travelling_gb, origin_station, destination_station, passenger_info, selected_seat)
    global total_price
    total_price = price
    return RedirectResponse(url="/payment", status_code=303)

@rt("/payment")
def get():
    return Container(
        H1("Payment"),
        Img(src=generate_qr("DEMO-PAYMENT-MOCK"), alt="Mock Payment QR"),
        P(f"Total price : {total_price}"),
        Form(
            Button("Done", type = "submit"),
            action = "/clear_info"
        )
    )

@rt("/clear_info")
def get():
    global passenger_info
    global ticket_amount
    global passenger_index
    global selected_seat
    global total_price
    global ticket_gb
    global new_date
    global new_travelling
    passenger_info = []
    ticket_amount = 0
    passenger_index = 0
    selected_seat = []
    total_price = 0
    ticket_gb = None
    new_date = None
    new_travelling = None
    return RedirectResponse(url = "/", status_code = 303)

@rt('/ticket_history')
def ticket_history(): 
    if not member:
        return Container(
            Head(Title("Access Denied")),
            Body(
                H1("You need to log in first."),
                Button("Go to Login", type="button", onclick="window.location.href='/login'"),
            )
        )
    
    invalid_ticket = member.search_all_invalid_ticket()
    if invalid_ticket == []:
        return Container(
            H6("You don't have any invalid ticket."),
            Form(
                Button("Go to Home page", type = "submit"),
                action = "/"
            )
        )
    return Container(
        H1("My Ticket History"),
        *[Card(
            H4(f"Ticket ID : {i.ticket_id}"),
            P(f"Name : {i.passenger_info.passenger_name}"),
            P(f"Bus : {i.bus.bus_id}"),
            P(f"Seat ID : {i.ticket_seat.seat_id}"),
            P(f"Origin Station : {i.origin_station}"),
            P(f"Destination Station : {i.destination_station}"),
            P(f"Date : {i.date}"),
            P(f"Time : {i.schedule.time}"),
            H6(f"Ticket Status : {i.ticket_status}")
        )for i in invalid_ticket]
    )
    
def generate_qr(ticket_id):
    qr = qrcode.make(ticket_id)
    buffered = BytesIO()
    qr.save(buffered, format="PNG")
    qr.save(f"qr_{ticket_id}.png")
    qr_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{qr_b64}"

@rt("/manage_booking")
def get():
    if member is None:
        return Container(
            Head(Title("Home Page")),
            Body(
                H1("You are not logged in."),
                Button("Go to Login", type="button", onclick="window.location.href='/login'")
            )
        )
    
    valid_ticket = member.search_all_valid_ticket()
    if valid_ticket == []:
        return Container(
            H6("You don't have any valid ticket."),
            Form(
                Button("Go to Home page", type = "submit"),
                action = "/"
            )
        )
    return Container(
        H1("Booking Management"),
        Form(
            Button("Cancel Ticket", hx_get = "/cancel_ticket", hx_target = "#management", hx_swap = "innerHTML"),
            Button("Postpone Ticket", hx_get = "/postpone_ticket", hx_target = "#management", hx_swap = "innerHTML"),
            Button("Change Info", hx_get = "/change_info", hx_target = "#management", hx_swap = "innerHTML"),
        ),
        Div(id="management"),
        *[Card(
            H4(f"Ticket ID : {i.ticket_id}"),
            P(f"Name : {i.passenger_info.passenger_name}"),
            P(f"Bus : {i.bus.bus_id}"),
            P(f"Seat ID : {i.ticket_seat.seat_id}"),
            P(f"Origin Station : {i.origin_station}"),
            P(f"Destination Station : {i.destination_station}"),
            P(f"Date : {i.date}"),
            P(f"Time : {i.schedule.time}"),
            H6(f"Ticket Status : {i.ticket_status}"),
            Img(src=generate_qr(i.ticket_id), alt="QR Code for Ticket")
        )for i in valid_ticket]
    )

@rt("/postpone_ticket", methods = "get")
def get():
    return Container(
        H2("Postpone the ticket"),
        Form(
            Label("Ticket ID:", Input(Type = "text", id = "ticket_id", placeholder = "Enter your ticket ID.", required = True)),
            Button("Enter", type = "submit"),
            method = "post",
            action = "/postpone_ticket"
        )
    )

@rt("/postpone_ticket", methods = "post")
def post(ticket_id: str):
    global ticket_gb
    ticket = member.search_ticket_by_ticket_id(ticket_id)
    if ticket == False:
        return Container(
            H1("Wrong Ticket ID"),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/"
            )
        )
    ticket_gb = ticket
    date_list = ticket.search_date_list()
    if len(date_list) == 1:
        return Container(
            H1("No Date Available To Postpone"),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/"
            )
        )
    return Container(
        Form(
            H1("Postpone Ticket"),
            H3("Your ticket ID is:"),
            P(ticket_id),
            Label("Available date", Select(name = "date")(Option(date, value = date) for date in date_list if date is not travelling_gb.date)),
            Button("Enter", Type = "submit"),
            method = "post",
            action = "/postpone_seat"
        )
    )

@rt("/postpone_seat", methods = "post")
def post(date: str):
    global new_date
    global new_travelling
    new_date = date
    new_travelling = system.search_travelling_by_schedule_and_date(ticket_gb.schedule, new_date)
    #print(new_travelling)
    available_seat = new_travelling.search_available_seat_list()
    #print(available_seat)
    return Container(
        H1("Seleat Seat"),
        Img(src = "https://i.ibb.co/SD22X6MX/bus-seat.png"),
        Form(
            H3(f"Select your seat"),
            Label("Available seat ID", Select(name = "new_seat_id")(Option(seat, value = seat) for seat in available_seat)),
            Button("Select", type = "submit"),
            method = "post",
            action = "/postpone"
        )
    )

@rt("/postpone", methods = "post")
def post(new_seat_id: str):
    member.postpone(ticket_gb.ticket_id, new_travelling, new_date, new_seat_id)
    #print(travelling_gb.search_available_seat_list())
    return RedirectResponse(url ="/postpone_complete", status_code = 303)

@rt("/postpone_complete", methods = "get")
def get():
    return Container(
        H1("Postpone Complete"),
        Form(
            Button("Done", type = "submit"),
            method = "get",
            action = "/clear_info"
        )
    )
    
@rt("/cancel_ticket")
def get():
    return Container(
        H2("Cancel Ticket"),
        Form(
            Label("Ticket ID:", Input(Type = "text", id = "ticket_id", placeholder = "Enter your ticket ID", required = True)),
            Button("Enter", type = "submit"),
            method = "post",
            action = "/cancel_ticket"
        )
    )

@rt("/cancel_ticket")
def post(ticket_id: str):
    result = member.cancel_ticket(ticket_id)
    if result == False:
        return Container(
            H1("Wrong Ticket ID"),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/"
            )
        )
    return Container(
        H1("Cancel Complete"),
        Form(
            Button("Done", type = "submit"),
            method = "get",
            action = "/"
        )
    )

@rt("/change_info")
def get():
    return Container(
        H2("Change Passenger Info"),
        Form(
            Label("Ticket ID:", Input(Type = "text", id = "ticket_id", placeholder = "Enter your ticket ID", required = True)),
            Button("Enter", hx_post = "/change_info_form", hx_target = "#info_form", hx_swap = "innerHTML")
        ),
        Div(id = "info_form")
    )

@rt("/change_info_form", methods = "post")
def create_form(ticket_id: str):
    ticket = member.search_ticket_by_ticket_id(ticket_id)
    if ticket == False:
        return Container(
            H1("Wrong Ticket ID"),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/"
            )
        )
    global ticket_gb
    ticket_gb = ticket_id
    return Form(
        Card(
            H3(f"Passenger Info"),
            Label("Name:", Input(Type="text", name="name", required=True)),
            Label("Tel:", Input(Type="text", name="tel", required=True)),
            Label("Email:", Input(Type="email", name="email", required=True))
        ),
        Button("Save", type="submit"),
        method = "post",
        action = "/save_change_passenger_info"  
    )

@rt("/save_change_passenger_info", methods = "post")
async def post(name: str = Form(...), tel: str = Form(...), email: str = Form(...)):
    member.change_info(ticket_gb, name, tel, email)
    return RedirectResponse(url="/change_complete", status_code=303)

@rt("/change_complete", methods = "get")
def get():
    return Container(
        H1("Change Info Complete"),
        Form(
            Button("Done", type = "submit"),
            method = "get",
            action = "/clear_info"
        )
    )
#########################################################
#manager
def admin_required():
    if not isinstance(manager, Manager):  # เช็คว่าเป็น admin หรือไม่
        return RedirectResponse("/", status_code=303)  # ถ้าไม่ใช่ให้ redirect กลับ
    else:
        return None

@rt("/home_manager")
def home_driver():
    if not isinstance(manager, Manager):
        return RedirectResponse("/", status_code=303)
    
    
    manager_name = manager.name

    return Container(
        Head(
            Title("Home Page"),
        ),
        Body(
            Header(
                Div(
                    Img(src="https://i.ibb.co/tT5dG3d4/image.png", alt="Logo", style="width: 100px; height: auto; margin-right: 20px;"),
                    Nav(
                        A("Add Schedule", hx_get="/add_schedule", hx_target="#menu"),
                        A("Add Travelling", hx_get="/add_travelling", hx_target="#menu"),
                        A("View Driver", hx_get="/view_driver", hx_target="#menu"),
                        A("View Travel", hx_get="/view_travelling", hx_target="#menu"),
                        A("Assign Driver", hx_get="/assign_drivers", hx_target="#menu"),
                        A("Logout", href="/login"),
                        Div(manager_name),
                    ),
                ),
                Div(id = "menu")
            )
        )
    )

@rt("/assign_drivers")
def get():
    redirect = admin_required()
    if redirect:
        return redirect
    
    available_travels = [travel for travel in system.travelling_list if travel.driver is None]
    if available_travels == []:
        return Container(
            H1("No Travelling To Assign"),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/home_manager"
            )
        )
    return Container(
        Titled("Assign Driver",
            Form(
                Label("รอบรถที่เปิดให้บริการ:"),
                Div(
                Select(
                    *(
                        [Option(selected_travel.fullname, value=selected_travel.id)]
                        if selected_travel else []
                    ) + [
                        Option(travel.fullname, value=travel.id)
                        for travel in available_travels
                    ],
                    id="id", name="id",
                    style="width: 90%; padding: 5px; margin-right: 10px;"
                ),
                Button("ตกลง", type="submit", style="width: 10%; padding: 8px;"),
                style="width: 100%; display: flex; align-items: center;"
                ),
                method="post", 
                action="/seclect_travel"
            ),
        ),
        Container(
            H1(f"Available Driver for {selected_travel.fullname}" if selected_travel else "Available Driver"),
            *[Card(
                H2(driver.name),
                P("Driver"),
                Form(
                    Input(type="hidden", name="driver_id", value=str(driver.user_id)),
                    Button("Assign", type="submit"),
                    method="post",
                    action="/assign"
                ),
            ) for driver in manager.search_available_driver(selected_travel)]
             if selected_travel else H1("Available Driver"),
        ),
        Form(
            Button("Home Page", type = "submit"),
            method = "get",
            action = "/home_manager",
        )
    )

@rt("/assign")
def post(driver_id: str):
    global selected_travel
    manager.assign_driver_to_travel(driver_id, selected_travel.id)
    return RedirectResponse("/assign_drivers_success", status_code=303)

@rt("/seclect_travel")
def post(id: str):
    global selected_travel
    selected_travel = manager.search_travelling_by_id(id)  # อัปเดตค่ารอบรถที่เลือก
    return RedirectResponse("/assign_drivers", status_code=303)

@rt("/assign_drivers_success")
def success():
    if admin_required():
        return admin_required()
    
    content = Titled("Successful",
        Card(
            H1(f"The system has added driver: {selected_travel.driver.name} to {selected_travel.id}"),
            P(f"Date: {selected_travel.date}"),
            P(f"Time: {selected_travel.time}"),
            P(f"Route: {selected_travel.name}"),
            P(f"Bus: {selected_travel.bus.bus_id}"),
            P(f"Driver: {selected_travel.driver.name}"),
            P(f"Route: {'-'.join([station.station_name for station in selected_travel.schedule.station_list])}"),
        ),
        H1("Assign driver"),
        Form(
            Button("assign more", type="submit"),
            method="post",
            action="/clear_and_redirect"
        ),
        Form(
            Button("Home Page", type = "submit"),
            method = "get",
            action = "/home_manager",
        )
    )
    
    return content

@rt("/add_travelling")
def get():
    if admin_required():
        return admin_required()
    
    return Titled("Add Travelling",
        Form(
            Label("เส้นทางที่เปิดให้บริการ:"),
            Select(
                *(
                    [Option(f"Schedule {selected_schedule.name}", value=selected_schedule.id)]
                    if selected_schedule else []
                )+[Option(f"Schedule {schedule.name}", value=schedule.id) for schedule in system.schedule if schedule != selected_schedule]+
                [Option(f"Add New Schedule", value="add_schedule")],
                id="schedule_id", name="schedule_id"
            ),
            Button("ตกลง", type="submit"),
            method="post",
            action="/select_schedule"
        ),
        Div(
            H1(f"Date for {selected_schedule.name}" if selected_schedule else "No schedule selected"),
            Label("เลือกวันที่เดินรถ:"),
            Form(
                Input(type="date", name="selected_date", id="selected_date", value=travel_date if travel_date else ""),
                Button("ตกลง", type="submit"),
                method="post",
                action="/select_date"
            ),
        )if selected_schedule else "",
        Div(
            H1(f"Available Bus for {selected_schedule.name}" if selected_schedule else ""),
            *[
                Card(
                    H3(bus.bus_id),
                    Form(
                        Input(type="hidden", name="bus_id", value=str(bus.bus_id)),
                        Button("Assign", type="submit"),
                        method="post",
                        action="/create_travel"
                    ),
                ) 
                for bus in system.get_avaliable_bus(travel_date, selected_schedule.time)
            ] if system.get_avaliable_bus(travel_date, selected_schedule.time) 
            else [
                H3("There is no bus service."),
                Form(
                    Button("กลับไปหน้าเลือกตารางเดินรถ", type="submit"),
                    method="post",
                    action="/return_add_travelling"
                )
            ]
        )if selected_schedule and travel_date else "",
        Div(
            H1(f"Station for {selected_schedule.name}" if selected_schedule else ""),
            *[
                Card(
                    H2(station.station_name),
                    P("ผ่าน"),
                ) 
                for station in selected_schedule.station_list
            ] if selected_schedule else H1(""),
        )if selected_schedule else "",
        Form(
            Button("Home Page", type = "submit"),
            method = "get",
            action = "/home_manager",
        )
    )

@rt("/select_schedule")
def post(schedule_id: str):
    if admin_required():
        return admin_required()
    global selected_schedule

    if schedule_id == "add_schedule":
        return RedirectResponse("/add_schedule", status_code=303)
    
    selected_schedule = manager.search_schedule_by_schedule_id(schedule_id)  # อัปเดตค่ารอบรถที่เลือก
    return RedirectResponse("/add_travelling", status_code=303)

@rt("/select_date")
def post(selected_date: str):
    if admin_required():
        return admin_required()
    
    global travel_date
    travel_date = selected_date
    return RedirectResponse("/add_travelling", status_code=303)

@rt("/return_add_travelling")
def post():
    if admin_required():
        return admin_required()
    
    global travel_date
    global selected_schedule
    travel_date = None
    selected_schedule = None
    return RedirectResponse("/add_travelling", status_code=303)

@rt("/create_travel")
def post(bus_id: str):
    if admin_required():
        return admin_required()
    
    global travel_date
    global selected_schedule
    global new_travelling
    bus = manager.search_bus_by_bus_id(bus_id)

    
    new_travelling = manager.add_travel(bus, selected_schedule, travel_date)

    travel_date = None
    selected_schedule = None
    return RedirectResponse("/add_travelling_success", status_code=303)

@rt("/add_travelling_success")
def success():
    if admin_required():
        return admin_required()
    global new_travelling
    return Titled("Successful",
         Card(
                H1("The system has added a travelling."),
                P(f"Date: {new_travelling.date}"),
                P(f"Time: {new_travelling.time}"),
                P(f"Route: {new_travelling.name}"),
                P(f"Bus: {new_travelling.bus.bus_id}"),
                P(f"Driver: {new_travelling.driver}"),
                P(f"Route: {'-'.join([station.station_name for station in new_travelling.schedule.station_list])}"),
        ),
        H1("Assign Driver"),
        Form(
            Button("Assign Driver", type="submit"),
            method="get",
            action="/assign_drivers",
        ),
        H1("Add more Traveling"),
        Form(
            Button("Add More", type="submit"),
            method="get",
            action="/add_travelling",
        ),
        H1("Home Page"),
        Form(
            Button("Home Page", type = "submit"),
            method = "get",
            action = "/home_manager",
        ),
        new_travelling = None
    )

selected_route = None

@rt("/add_schedule")
def success():
    if admin_required():
        return admin_required()
    global new_schedule
    global new_route
    return Titled("Add Schedule",
            Label("เลือกเวลาให้บริการ:"),
            Form(
                Input(type="time", name="schedule_time", id="schedule_time", value=new_schedule.time.split("-")[0] if new_schedule else "", required = True),
                Button("ตกลง", type="submit") if not(new_schedule) else "",
                method="post",
                action="/select_time"
            ),
            Div(
                Form(
                Label("เส้นทางที่เปิดให้บริการ:"),
                Select(
                    *(
                        [Option(f"Route {selected_route.route_name}", value=selected_route.route_name)]
                        if selected_route else []
                    )+[Option(f"Route {route.route_name}", value=route.route_name) for route in system.route_list if route != selected_route]+
                    [Option(f"Add New Route", value="add_Route")],
                    id="route_name", name="route_name"
                ),
                Button("ตกลง", type="submit"),
                method="post",
                action="/select_route"
                ),
            )if new_schedule and not(selected_route) else "",
            Div(
                Card(
                    H1("Route: ", id="route_display"),
                    P(f"Route: {new_schedule.time}")
                )if new_schedule and (selected_route == "add_Route") else H1(""),
            ),
            Div(
                H1(f"Create Route from station" if new_schedule else ""),
                Form(
                    *[
                        Card(
                            H1(f"Station : {station.station_name}"),
                            Input(
                                type="checkbox",
                                name=f"station_{station.station_id}",
                                id=f"station_{station.station_id}",
                                onchange=f"updateHiddenInput()",
                            ),
                            Label(station.station_id, **{"for": f"station_{station.station_id}"}),
                            H3("ไม่ผ่าน", id=f"status_{station.station_id}")
                        )
                        for station in system.station_list
                    ],
                    Input(type="hidden", name="stations", id="stations"),
                    Button("บันทึกเส้นทาง", type="submit"),
                    method="post",
                    action="/create_route"
                ),
                Script("""
                     let selectedStations = []; // เก็บค่าตามลำดับที่กด

                    function updateHiddenInput() {
                        let checkboxes = document.querySelectorAll("input[type='checkbox']");
                        let selectedSet = new Set(selectedStations); // ใช้ Set เพื่อตรวจค่าซ้ำชั่วคราว

                        checkboxes.forEach(cb => {
                            let stationId = cb.id.split("_")[1]; // ดึงค่า station id
                            let statusText = document.getElementById("status_" + stationId);

                            if (cb.checked) {
                                if (!selectedSet.has(stationId)) {  // ถ้ายังไม่มีใน list ให้เพิ่ม
                                    selectedStations.push(stationId);
                                }
                                statusText.innerText = "ผ่าน";
                            } else {
                                selectedStations = selectedStations.filter(id => id !== stationId); // เอาออกจากลิสต์
                                statusText.innerText = "ไม่ผ่าน";
                            }
                        });

                        document.getElementById("stations").value = selectedStations.join(",");

                        // อัปเดต Route Display
                        let routeText = selectedStations.length > 0 
                            ? "Route: " + selectedStations.join(" → ") 
                            : "Route: ยังไม่ได้เลือกเส้นทาง";
                        document.getElementById("route_display").innerText = routeText;
                    }
                """)
            ) if new_schedule and (selected_route == "add_Route") else H1(""),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/home_manager"
            )
    )

@rt("/select_time")
def post(schedule_time: str):
    if admin_required():
        return admin_required()
    global new_schedule
    new_schedule = manager.create_schedule(schedule_time)
    return RedirectResponse("/add_schedule", status_code=303)

@rt("/select_route")
def post(route_name: str):
    if admin_required():
        return admin_required()
    
    global selected_route
    global new_schedule
    global new_route

    if route_name == "add_Route":
        selected_route = "add_Route"
    else:
        selected_route = next((route for route in system.route_list if route.route_name == route_name), None)
        if selected_route:
            new_route = selected_route
            manager.add_route(new_route)
            new_schedule.route = new_route
            return RedirectResponse("/add_schedule_success", status_code=303)
        else:
            return RedirectResponse("/add_schedule", status_code=303)

    return RedirectResponse("/add_schedule", status_code=303)

@rt("/create_route")
def post(stations: str):
    if admin_required():
        return admin_required()
    
    if not(stations):
        return RedirectResponse("/add_schedule", status_code=303)

    stations_name_list = stations.split(",")

    global new_schedule
    global new_route

    station_list = []

    for station_id in stations_name_list:
        station = manager.search_station_by_id(station_id)
        if station:
            station_list.append(station)

    for route in system.route_list:
        if route.station_list == station_list:
            return RedirectResponse("/have_this", status_code=303)
    
    route_name = "Route : "
    route_name   += '-'.join([station.station_id.replace("station", "") for station in station_list])

    
    new_route = Route(route_name)
    for station in station_list:
        new_route.add_station_list(station)

    manager.add_route(new_route)
    new_schedule.route = new_route

    return RedirectResponse("/add_schedule_success", status_code=303)

@rt("/have_this")
def have_this():
    if admin_required():
        return admin_required()
    global new_schedule
    global new_route
    global selected_route
    system.remove_schedule(new_schedule)

    new_schedule = None
    new_route = None
    selected_route = None

    content = Titled("Try again.",
        Card(
            H1("The system already has this route."),
            Card(
                H1("add schedule"),
                Form(
                    Button("add more schedule", type="submit"),
                    method="post",
                    action="/clear_and_add_schedule"
                ),
                H1("Home Page"),
                Form(
                    Button("Home Page", type="submit"),
                    method="get",
                    action="/home_manager"
                ),
            ),
        )
    )
    return content

@rt("/add_schedule_success")
def success():
    if admin_required():
        return admin_required()
    global new_schedule
    global new_route
    content = Titled("Successful",
        Card(
            H1(f"The system has added schedule and route:"),
            P(f"Time: {new_schedule.time}"),
            P(f"Schedule: {new_schedule.name}"),
            P(f"Route: {'-'.join([station.station_name for station in new_schedule.station_list])}")
        ),
        H1("add travelling"),
        Form(
            Button("add travelling", type="submit"),
            method="post",
            action="/clear_and_add_travelling"
        ),
        H1("add schedule"),
        Form(
            Button("add more schedule", type="submit"),
            method="post",
            action="/clear_and_add_schedule"
        ),
        H1("Home Page"),
        Form(
            Button("Home Page", type="submit"),
            method="get",
            action="/home_manager"
        ),
    )
    
    return content

@rt("/clear_and_add_travelling", methods=["POST"])
def clear_and_redirect():
    if admin_required():
        return admin_required()
    global new_schedule
    global new_route
    global selected_route
    new_schedule = None
    new_route = None
    return Redirect("/add_travelling")

@rt("/clear_and_add_schedule", methods=["POST"])
def clear_and_redirect():
    if admin_required():
        return admin_required()
    global new_schedule
    global new_route
    global selected_route
    new_schedule = None
    new_route = None
    selected_route = None
    return Redirect("/add_schedule")

@rt('/view_travelling')
def view_travelling():
    matching_travels = system.travelling_list
    return Container(
        *[
            Card(
                Div(
                    P(f"Date: {travel.date}"),
                    P(f"Bus ID: {travel.bus.bus_id}")
                ),
                Div(
                    P(f"Time: {travel.schedule.time}"),
                    P(f"Location: {travel.bus.bus_location}")
                ),
                P(f"Driver: {travel.driver.name}"),
                P(f"Route: {'-'.join([station.station_name for station in travel.schedule.route.station_list])}"),

            ) for travel in matching_travels if travel.driver  
        ]
    )

@rt("/view_driver")
def get():

    if admin_required():
        return admin_required()
    user_divs = []
    
    for user in system._System__user_list:
        if isinstance(user, Driver):
            user.update_status(system.travelling_list)
            user_divs.append(
                Card(
                    Img(src="https://i.ibb.co/8ncHQ35v/default-avatar-profile-icon-social-media-user-image-gray-avatar-icon-blank-profile-silhouette-illust.png", 
                        alt="Image Description", style="width: 100px; height: 100px; transition: all 1s ease;"),
                    Div(
                        H1(user.name), 
                        P(user.__class__.__name__),
                        P(f"การเข้าทำงาน: {user.status}"), 
                        
                    ),
                )
            )
    
    return Main(
        H1("รายชื่อพนักงาน"),
        *user_divs,
    )

@rt("/clear_and_redirect", methods=["POST"])
def clear_and_redirect():
    global selected_travel
    selected_travel = None
    return Redirect("/assign_drivers")

############################################
#Driver
@rt("/home_driver")

def home_driver(): 
    if not isinstance(driver, Driver):
        return RedirectResponse("/", status_code=303)
    driver_name = driver.name
    return Container(
        Head(
            Title("Home Page"),
        ),
        Body(
            Header(
                Div(
                    Img(src="https://i.ibb.co/tT5dG3d4/image.png", alt="Logo", style="width: 100px; height: auto; margin-right: 20px;"),
                    H2(f"Current Status : {driver.status}"),
                    Nav(
                        A("Status change", hx_get="/driver_status", hx_target="#menu"),
                        A("View Assign Travelling", hx_get="/assign_travelling", hx_target="#menu"),
                        A("Ticket check", hx_get="/check_ticket", hx_target="#menu"),
                        A("Logout", href="/login"),
                        Div(driver_name),
                    ),
                    Div(id= "menu")
                )
            )
        ),
    )

    
@rt("/check_ticket", methods = "get")
def get():
    if not isinstance(driver, Driver):
        return RedirectResponse("/", status_code=303)
    
    return Container(
        H1("Check Ticket"),
        H3("Upload QR Code"),
        Form(
            Input(type="file", name="qr_image", accept="image/*", required = True),
            Button("Upload", type="submit"),
            method="post",
            action="/set_ticket_status",
            enctype="multipart/form-data"
        ),
        Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/home_driver"
            )
    )

@rt("/set_ticket_status", methods = "post")
async def post(request):
    body = await request.body()
    content_type = request.headers.get("Content-Type")

    boundary = content_type.split("boundary=")[1].encode()
    parts = body.split(b"--" + boundary)

    file_part = None
    for part in parts:
        if b'filename="' in part:
            file_part = part
            break

    if not file_part:
        return Titled("Not Found",
            Card(
                H1("File Not Found"),
                A("Check Another Ticket", href="/check_ticket")
            )
        )

    file_data = file_part.split(b"\r\n\r\n")[1].rstrip(b"\r\n--")

    image = Image.open(BytesIO(file_data))

    decoded_objects = decode(image)
    
    if not decoded_objects:
        return Titled("",
            Card(
                H1("QR Not Found"),
                A("Check Another Ticket", href="/check_ticket")
            )
        )
    
    ticket_id = decoded_objects[0].data.decode('utf-8')

    result = driver.check_ticket(ticket_id)
    print(result)
    if result == True:
        return Container(
            H1("Check Ticket Complete"),
            Form(
                Button("Check Another Ticket", type = "submit"),
                method = "get",
                action = "/check_ticket"
            ),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/home_driver"
            )
        )
    if result == False:
        return Container(
            H1("This Ticket is Invalid"),
            Form(
                Button("Check Another Ticket", type = "submit"),
                method = "get",
                action = "/check_ticket"
            ),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/home_driver"
            )
        )
    if result == None:
        return Container(
            H1("This Ticket is for another driver"),
            Form(
                Button("Check Another Ticket", type = "submit"),
                method = "get",
                action = "/check_ticket"
            ),
            Form(
                Button("Home Page", type = "submit"),
                method = "get",
                action = "/home_driver"
            )
        )

@rt("/driver_status", methods="get")
def status():
    if not isinstance(driver, Driver):
        return RedirectResponse("/", status_code=303)
    
    return Container(
        Form(
            Div(
                H2('Update Driver Status'),
                Label('Select Status'),
                Select(
                    Option("Available", value="Available"),
                    Option("Unavailable", value="Unavailable"),
                    name='status'
                ),
                Button('Update Status', type='submit'),
            ),
            method='POST',
            action = "/save_driver_status"
        )
    )

@rt("/save_driver_status", methods = "post")
def set_driver_status(status: str):
    driver.status = status
    return RedirectResponse(url="/home_driver", status_code=303)

@rt('/assign_travelling')
def view_travelling():
    matching_travels = driver.search_travelling_by_driver()
    return Container(
        *[
            Card(
                Div(
                    P(f"Date: {travel.date}"),
                    P(f"Bus ID: {travel.bus.bus_id}")
                ),
                Div(
                    P(f"Time: {travel.schedule.time}"),
                    P(f"Location: {travel.bus.bus_location}")
                ),
                P(f"Route: {'-'.join([station.station_name for station in travel.schedule.route.station_list])}"),

            ) for travel in matching_travels
        ]
    )

serve()