#pip install opencv-python pyzbar pillow
#pip install pillow
#pip install qrcode
#pip install opencv-python pyzbar

from fasthtml.common import *
import qrcode
from io import BytesIO
import base64
from datetime import datetime, timedelta
from PIL import Image
from pyzbar.pyzbar import decode


class System:
    def __init__(self):
        self.__user_list = []
        self.__bus_list = []
        self.__schedule_list = []
        self.__travelling_list = []
        self.__station_list = []
        self.__route_list = []
        self.__travel_id = 0
        self.__counter = 0
        self.__schedule_id = 0
        self.__station_id = 0

    def add_user_list(self, user):
        self.__user_list.append(user)
        return True
    
    def add_bus_list(self, bus):
        self.__bus_list.append(bus)
        return True
    
    def add_travelling_list(self, travelling):
        self.__travelling_list.append(travelling)
        return True
    
    def add_station_list(self, station):
        self.__station_list.append(station)
        return True
    
    def add_route_list(self, route):
        self.__route_list.append(route)
        return True
    
    def add_schedule(self, schedule):
        self.__schedule_list.append(schedule)

    def search_user_by_id(self, id):
        for user in self.__user_list:
            if user.user_id == id:
                return user
        return False
    
    def search_driver_by_id(self, user_id):  
        for user in self.__user_list:
            if isinstance(user, Driver) and user.user_id == user_id:
                return user
        return None
    
    def search_member(self):
        member_list = []
        for user in self.__user_list:
            if isinstance(user, Member):
                member_list.append(user)
        return member_list
    
    def search_driver(self):
        driver_list = []
        for user in self.__user_list:
            if isinstance(user, Driver):
                driver_list.append(user)
        return driver_list
    
    def search_available_driver(self, travelling):
        available_driver_list = []
        date = travelling.date
        time = travelling.time

        for driver in self.search_driver():
            if driver.check_status(self.__travelling_list, date, time):  
                available_driver_list.append(driver)

        return available_driver_list
    
    def search_travelling_by_id(self, id):
        for travel in self.__travelling_list:
            if travel.id == id:
                return travel
        return None
    
    def search_travelling_by_driver(self, driver):
        driver_travelling = []
        for travel in self.travelling_list:
            if travel.driver == driver:
                driver_travelling.append(travel)
        return driver_travelling
    
    def search_travelling_by_schedule_and_date(self, schedule, date):
        for travelling in self.travelling_list:
            if travelling.date == date and travelling.schedule == schedule:
                return travelling
        return False
    
    def search_schedule_by_schedule_id(self, schedule_id):
        for schedule in self.__schedule_list:
            if schedule.id == schedule_id:
                return schedule
        return None
    
    def search_bus_by_bus_id(self, bus_id):
        for bus in self.__bus_list:
            if bus.bus_id == bus_id:
                return bus
        return None
    
    def search_ticket_by_driver(self, driver_id):
        all_ticket_list = []
        all_member = self.search_member()
        for member in all_member:
            for ticket in member.search_all_ticket():
                ticket_driver = self.search_travelling_by_schedule_and_date(ticket.schedule, ticket.date).driver
                if ticket_driver.user_id == driver_id:
                    print(ticket_driver.user_id)
                    print(driver_id)
                    all_ticket_list.append(ticket)
        return all_ticket_list

    def create_travelling(self, bus, schedule, date):
        letter = chr(65 + (self.__counter % 26))
        self.__counter += 1 
        #print(letter)
        new_travelling = Travelling(self.create_travel_id(),bus, schedule, None, date)
        for i in range(1,11):
            if i < 10:
                seats_id = f"{letter}00{str(i)}"
            else:
                seats_id = f"{letter}0{str(i)}"
            new_travelling.add_seat_list(TravellingSeats(seats_id))
        schedule.add_date_list(date)
        return new_travelling
    def get_avaliable_bus(self, date, time):
        available_bus_list = []
        for bus in self.__bus_list:
            if bus.get_status(self.__travelling_list, date, time):
                available_bus_list.append(bus)
        return available_bus_list
    
    def create_travel_id(self):
        self.__travel_id += 1
        return "TRL"+str(self.__travel_id)
    
    def create_schedule_id(self):
        self.__schedule_id += 1
        return "SCH"+str(self.__schedule_id)
    
    def create_schedule(self, time):
        start_time = datetime.strptime(time, "%H:%M")

        end_time = start_time + timedelta(hours=4)

        str_time = f"{start_time.strftime('%H:%M')}-{end_time.strftime('%H:%M')}"

        new_schedule = Schedule(self.create_schedule_id(), None, str_time)
        system.add_schedule(new_schedule)

        return new_schedule
    
    def create_station_id(self):
        self.__station_id += 1
        return "station"+str(self.__station_id)
    
    def search_station_by_id(self, id):
        for station in self.__station_list:
            if station.station_id == id:
                return station
        return None
    
    def find_matching_travels(self, origin_station_name, destination_station_name, selected_date=''):
        matching_travels = []
        for travelling in self.__travelling_list:
            route = travelling.schedule.route
            station_list = [station.station_name for station in route.station_list]
            if origin_station_name in station_list and destination_station_name in station_list:
                origin_index = station_list.index(origin_station_name)
                destination_index = station_list.index(destination_station_name)      
                if origin_index < destination_index:
                    if selected_date:
                        if selected_date == travelling.date:
                            matching_travels.append(travelling)
                    elif not selected_date:
                        matching_travels.append(travelling)
        return matching_travels
    
    def get_all_unique_dates(self):
        unique_dates = set()
        for travelling in self.__travelling_list:
            unique_dates.update(travelling.schedule.date_list)
        return sorted(unique_dates)
    
    def book(self, user_id, amount, travelling, origin_station, destination_station, info_list, seat_id):
        booking = Booking(user_id, amount, origin_station, destination_station)
        for i in range(amount):
            passenger_info = PassengerInfo(info_list[i].name, info_list[i].tel, info_list[i].email)
            seat = self.pick_seat(travelling, seat_id[i])
            id = travelling.id + seat.seat_id
            ticket = Ticket(id, origin_station, destination_station, travelling.schedule, passenger_info, travelling.bus, seat)
            ticket.date = travelling.date
            booking.add_passenger_info(passenger_info)
            booking.add_ticket_list(ticket)
        price = booking.price
        member = self.search_user_by_id(user_id)
        member.add_booking_list(booking)
        return price
    
    def pick_seat(self, travelling, seat_id):
        picked_seat = travelling.search_seat_by_id(seat_id)
        if picked_seat == False or picked_seat.seat_status == "Unavailable":
            return False
        picked_seat.seat_status = "Unavailable"
        return picked_seat
    
    def postpone(self, user_id, ticket_id, new_travelling, new_date, new_seat_id):
        member = self.search_user_by_id(user_id)
        ticket = member.search_ticket_by_ticket_id(ticket_id)
        ticket.ticket_seat.seat_status = "Available"
        new_seat = self.pick_seat(new_travelling, new_seat_id)
        ticket.bus = new_travelling.bus
        ticket.ticket_seat = new_seat
        ticket.date = new_date
        return True
    
    def cancel_ticket(self, user_id, ticket_id):
        member = self.search_user_by_id(user_id)
        booking = member.search_booking_by_ticket_id(ticket_id)
        if booking == False:
            return False
        ticket = booking.search_ticket_by_ticket_id(ticket_id)
        ticket.ticket_seat.seat_status = "Available"
        booking.remove_ticket(ticket)
        if booking.ticket_list == []:
            member.remove_booking(booking)
        return True
    
    def change_info(self, user_id, ticket_id, name, tel, email):
        member = self.search_user_by_id(user_id)
        booking = member.search_booking_by_ticket_id(ticket_id)
        ticket = booking.search_ticket_by_ticket_id(ticket_id)
        info = ticket.passenger_info
        if name is not None:
            info.passenger_name = name
        if tel is not None:
            info.passenger_tel = tel
        if email is not None:
            info.passenger_email = email
        return True
    
    def check_ticket(self, driver_id, ticket_id):
        all_ticket = self.search_ticket_by_driver(driver_id)
        for ticket in all_ticket:
            if ticket.ticket_id == ticket_id:
                if ticket.ticket_status == "Valid":
                    ticket.ticket_status = "Invalid"
                    print(ticket.ticket_id)
                    print(ticket.ticket_status)
                    return True
                elif ticket.ticket_status == "Invalid":
                    return False
        return None

    def remove_schedule(self, schedule):
        self.__schedule_list.remove(schedule)       
    
    @property
    def user_list(self):
        return self.__user_list
    @property
    def bus_list(self):
        return self.__bus_list
    @property
    def travelling_list(self):
        return self.__travelling_list
    @property
    def station_list(self):
        return self.__station_list
    @property
    def route_list(self):
        return self.__route_list
    @property
    def booking_list(self):
        return self.__booking_list
    @property
    def schedule(self):
        return self.__schedule_list
    
class User:
    def __init__(self, email, password, name, citizen_id, user_id):
        self.__email = email
        self.__password = password
        self.__name = name
        self.__citizen_id = citizen_id
        self.__user_id = user_id

    @property
    def email(self):
        return self.__email
    
    @property
    def password(self):
        return self.__password
    
    @property
    def name(self):
        return self.__name
    
    @property
    def citizen_id(self):
        return self.__citizen_id
    
    @property
    def user_id(self):
        return self.__user_id
    
class Member(User):
    def __init__(self, email, password, name, citizen_id, user_id):
        super().__init__(email, password, name, citizen_id, user_id)
        self.__booking_list = []

    def book(self, amount, travelling, origin_station, destination_station, passenger_info, seat_id):
        return system.book(super().user_id, amount, travelling, origin_station, destination_station, passenger_info, seat_id)
    
    def search_booking_by_ticket_id(self, ticket_id):
        for booking in self.__booking_list:
            for ticket in booking.ticket_list:
                if ticket_id == ticket.ticket_id:
                    return booking
        return False
                
    def search_all_ticket(self):
        all_ticket_list = []
        for booking in self.__booking_list:
            for ticket in booking.ticket_list:
                all_ticket_list.append(ticket)
        return all_ticket_list
    
    def search_all_valid_ticket(self):
        valid_ticket = []
        all_ticket = self.search_all_ticket()
        if all_ticket == []:
            return valid_ticket
        for ticket in all_ticket:
            if ticket.ticket_status == "Valid":
                valid_ticket.append(ticket)
        return valid_ticket
    
    def search_all_invalid_ticket(self):
        invalid_ticket = []
        all_ticket = self.search_all_ticket()
        if all_ticket == []:
            return invalid_ticket
        for ticket in all_ticket:
            if ticket.ticket_status == "Invalid":
                invalid_ticket.append(ticket)
        return invalid_ticket
    
    def search_ticket_by_ticket_id(self, ticket_id):
        booking = self.search_booking_by_ticket_id(ticket_id)
        if booking == False:
            return False
        ticket = booking.search_ticket_by_ticket_id(ticket_id)
        return ticket
    
    def add_booking_list(self, booking):
        self.__booking_list.append(booking)
        return True
    
    def remove_booking(self, booking):
        self.__booking_list.remove(booking)
        return True
    
    def postpone(self, ticket_id, new_travelling, new_date, new_seat_id):
        system.postpone(super().user_id, ticket_id, new_travelling, new_date, new_seat_id)
        return True
    
    def cancel_ticket(self, ticket_id):
        return system.cancel_ticket(super().user_id, ticket_id)
    
    def change_info(self, ticket_id, name = None, tel = None, email = None):
        system.change_info(super().user_id, ticket_id, name, tel, email)
        return True
    
    @property
    def booking_list(self):
        return self.__booking_list

class Manager(User):
    def __init__(self, email, password, name, citizen_id, user_id):
        super().__init__(email, password, name, citizen_id, user_id)

    def add_travel(self, bus, schedule, date):
        new_travel = system.create_travelling(bus, schedule, date)
        system.add_travelling_list(new_travel)
        return new_travel
    
    def search_schedule_by_schedule_id(self, schedule_id):
        return system.search_schedule_by_schedule_id(schedule_id)
    
    def search_bus_by_bus_id(self, bus_id):
        return system.search_bus_by_bus_id(bus_id)
    
    def create_schedule(self, time):
        return system.create_schedule(time)
    
    def search_station_by_id(self, station_id):
        return system.search_station_by_id(station_id)
    
    def add_route(self, route):
        return system.add_route_list(route)

    def set_driver(self, travel, driver):
        if isinstance(travel, Travelling) and isinstance(driver, Driver):
            return travel.set_driver(driver)
    
    def search_travelling_by_id(self, id):
        return system.search_travelling_by_id(id)

    def add_user(self, user):
        system.add_user(user)

    def assign_driver_to_travel(self, driver_id, id):
        driver = system.search_driver_by_id(driver_id)
        travelling = system.search_travelling_by_id(id)
        if driver and travelling:
            travelling.set_driver(driver)

    def search_available_driver(self, travelling):
        return system.search_available_driver(travelling)
    
class Driver(User):
    def __init__(self, email, password, name, citizen_id, user_id, status):
        super().__init__(email, password, name, citizen_id, user_id)
        self.__status = status

    def check_ticket(self, ticket_id):
        return system.check_ticket(super().user_id, ticket_id)

    def search_travelling_by_driver(self):
        return system.search_travelling_by_driver(self)
    
    @property
    def status(self):
        return self.__status

    @status.setter
    def status(self, new_status):
        self.__status = new_status
    
    def update_status(self, travelling_list):
        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        current_time_str = now.strftime("%H:%M")
        current_time = datetime.strptime(current_time_str, "%H:%M")

        def convert_to_time(time_str):
            return datetime.strptime(time_str, "%H:%M")

        def parse_schedule(schedule_str):
            start_time_str, end_time_str = schedule_str.split('-')
            return (convert_to_time(start_time_str), convert_to_time(end_time_str))

        for travel in travelling_list:
            if travel.driver == self and travel.date == date:
                travel_start_time, travel_end_time = parse_schedule(travel.time)
                if travel_start_time <= current_time <= travel_end_time:
                    self.__status = "On Duty"
                    break

        return "Done"

    def check_status(self, travelling_list, date, time):

        def convert_to_time(time_str):
            return datetime.strptime(time_str, "%H:%M")

        def parse_schedule(schedule_str):
            start_time_str, end_time_str = schedule_str.split('-')
            return (convert_to_time(start_time_str), convert_to_time(end_time_str))

        new_start_time, new_end_time = parse_schedule(time)

        if (self.__status == "Unavailable"):
             return False

        for travel in travelling_list:
            if travel.driver == self and travel.date == date:
                travel_start_time, travel_end_time = parse_schedule(travel.time)

                if (new_start_time < travel_end_time and new_end_time > travel_start_time):
                    return False
        return True

class Ticket:
    def __init__(self, ticket_id, origin_station, destination_station, schedule, passenger_info, bus, ticket_seat):
        self.__ticket_id = ticket_id
        self.__origin_station = origin_station
        self.__destination_station = destination_station
        self.__schedule = schedule
        self.__date = None
        self.__passenger_info = passenger_info
        self.__ticket_status = "Valid"
        self.__bus = bus
        self.__ticket_seat = ticket_seat

    def search_date_list(self):
        return self.__schedule.date_list
    
    @property
    def ticket_id(self):
        return self.__ticket_id
    
    @property
    def origin_station(self):
        return self.__origin_station
    
    @property
    def destination_station(self):
        return self.__destination_station
    
    @property
    def schedule(self):
        return self.__schedule
    
    @property
    def date(self):
        return self.__date
    
    @date.setter
    def date(self, date):
        self.__date = date
        return True
    
    @property
    def passenger_info(self):
        return self.__passenger_info
    
    @property
    def ticket_status(self):
        return self.__ticket_status
    
    @ticket_status.setter
    def ticket_status(self, new_status):
        self.__ticket_status = new_status
        return True
    
    @property
    def bus(self):
        return self.__bus
    
    @bus.setter
    def bus(self, new_bus):
        self.__bus = new_bus

    @property
    def ticket_seat(self):
        return self.__ticket_seat
    
    @ticket_seat.setter
    def ticket_seat(self, new_seat):
        self.__ticket_seat = new_seat
        return True
    
class Booking:
    def __init__(self, user_id, ticket_amount, origin_station, destination_station):
        self.__user_id = user_id
        self.__passenger_info_list = []
        self.__ticket_amount = ticket_amount
        self.__ticket_list = []
        self.__price = ticket_amount * 180
        self.__origin_station = origin_station
        self.__destination_station = destination_station

    def search_ticket_by_ticket_id(self, ticket_id):
        for ticket in self.__ticket_list:
            if ticket.ticket_id == ticket_id:
                return ticket
        return False
    
    def add_passenger_info(self, info):
        self.__passenger_info_list.append(info)

    def add_ticket_list(self, ticket):
        self.__ticket_list.append(ticket)
        return True
    
    def remove_ticket(self, ticket):
        self.__ticket_list.remove(ticket)
        return True
    
    @property
    def passenger_info_list(self):
        return self.__passenger_info_list
    
    @property
    def ticket_list(self):
        return self.__ticket_list
    
    @property
    def price(self):
        return self.__price
    
class PassengerInfo:
    def __init__(self, passenger_name, passenger_tel, passenger_email):
        self.__passenger_name = passenger_name
        self.__passenger_tel = passenger_tel
        self.__passenger_email = passenger_email

    @property
    def passenger_name(self):
        return self.__passenger_name
    
    @passenger_name.setter
    def passenger_name(self, new_name):
        self.__passenger_name = new_name
        return True
    
    @property
    def passenger_tel(self):
        return self.__passenger_tel
    
    @passenger_tel.setter
    def passenger_tel(self, new_tel):
        self.__passenger_tel = new_tel
        return True
    
    @property
    def passenger_email(self):
        return self.__passenger_email
    
    @passenger_email.setter
    def passenger_email(self, new_email):
        self.__passenger_email = new_email
        return True

class Station:
    def __init__(self,station_id, station_name):
        self.__station_name = station_name
        self.__station_id = station_id

    @property
    def station_id(self):
        return self.__station_id
    
    @property
    def station_name(self):
        return self.__station_name

class Route:
    def __init__(self, route_name):
        self.__route_name = route_name
        self.__station_list = []

    def add_station_list(self, station):
        self.__station_list.append(station)
        return True
    
    @property
    def route_name(self):
        return self.__route_name
    
    @route_name.setter
    def route_name(self, new_name):
        self.__route_name = new_name

    @property
    def station_list(self):
        return self.__station_list

class Schedule:
    def __init__(self, schedule_id,route, time):
        self.__schedule_id = schedule_id
        self.__route = route
        self.__date_list = []
        self.__time = time

    def add_date_list(self, date):
        self.__date_list.append(date)

    @property
    def id(self):
        return self.__schedule_id
    
    @property
    def route(self):
        return self.__route
    
    @route.setter
    def route(self, new_route):
        self.__route = new_route

    @property
    def date_list(self):
        return self.__date_list
    
    @property
    def time(self):
        return self.__time
    
    @property
    def station_list(self):
        return self.__route.station_list
    
    @property
    def name(self):
        return str(self.__schedule_id)+" "+str(self.__route.route_name)+" "+str(self.__time)

class Travelling:
    def __init__(self, id, bus, schedule, driver, date):
        self.__id = id
        self.__bus = bus
        self.__schedule = schedule
        self.__seat_list = []
        self.__driver = driver
        self.__date = date
        
    def add_seat_list(self, seat):
        self.__seat_list.append(seat)
        return True
    
    def search_available_seat_list(self):
        available_seat_list =[]
        for seat in self.__seat_list:
            if seat.seat_status == "Available":
                available_seat_list.append(seat.seat_id)
        return available_seat_list
    
    def search_seat_by_id(self, id):
        for seat in self.__seat_list:
            if seat.seat_id == id:
                return seat
        return False
    
    @property
    def id(self):
        return self.__id
    
    @property
    def bus(self):
        return self.__bus
    
    @property
    def schedule(self):
        return self.__schedule
    
    @property
    def seat_list(self):
        return self.__seat_list
    
    @property
    def driver(self):
        return self.__driver
    
    def set_driver(self, driver):
        self.__driver = driver

    @property
    def date(self):
        return self.__date
    
    @property
    def time(self):
        return self.__schedule.time
    
    @property
    def name(self):
        str_name = self.__schedule.name
        str_name += " Time: "
        str_name += self.time
        return str_name
    
    @property
    def fullname(self):
        str_name = self.__schedule.name
        str_name += " Date: "
        str_name += self.date
        return str_name
    
class Bus:
    def __init__(self, bus_id, bus_location, bus_status):
        self.__bus_id = bus_id
        self.__bus_location = bus_location
        self.__seat_list = []
        self.__bus_status = bus_status

    def add_seat_list(self, id):
        self.__seat_list.append(id)
        return True
    
    def get_status(self, travelling_list, date, time):
        def convert_to_time(time_str):
            return datetime.strptime(time_str, "%H:%M")

        def parse_schedule(schedule_str):
            start_time_str, end_time_str = schedule_str.split('-')
            return (convert_to_time(start_time_str), convert_to_time(end_time_str))
        
        new_start_time, new_end_time = parse_schedule(time)

        for travel in travelling_list:
            if travel.bus == self and travel.date == date:
                travel_start_time, travel_end_time = parse_schedule(travel.time)
                
                if (new_start_time < travel_end_time and new_end_time > travel_start_time):
                    return False
        return True
    
    @property
    def bus_id(self):
        return self.__bus_id
    
    @property
    def bus_location(self):
        return self.__bus_location
    
    @property
    def bus_status(self):
        return self.__bus_status
    
    @property
    def seat_list(self):
        return self.__seat_list
    
class Seats:
    def __init__(self, seat_id):
        self.__seat_id = seat_id

    @property
    def seat_id(self):
        return self.__seat_id

class TravellingSeats(Seats):
    def __init__(self, seat_id):
        super().__init__(seat_id)
        self.__seat_status = "Available"

    @property
    def seat_status(self):
        return self.__seat_status
    
    @seat_status.setter
    def seat_status(self, status):
        self.__seat_status = status
        return True
    
system = System()
def add_data(): 
     # เพิ่มผู้ใช้
    system.add_user_list(Member("doe@example.com", "123", "John Doe", "123456789", "M001"))
    system.add_user_list(Member("son@example.com", "456", "John Son", "987654321", "M002"))
    system.add_user_list(Driver("cena@example.com", "789", "John Cena", "147852369", "D001", "Available"))
    system.add_user_list(Driver("stones@example.com", "987", "John Stones", "963258741", "D002", "Available"))
    system.add_user_list(Driver("moma@example.com", "654", "John Moma", "123698745", "D003", "Available"))
    system.add_user_list(Manager("admin@example.com", "321", "admin", "741852963", "1"))
    
    # เพิ่มรถบัส
    system.add_bus_list(Bus("B001", "StationA", "Ontime"))
    system.add_bus_list(Bus("B002", "StationB", "Late"))
    system.add_bus_list(Bus("B003", "Station3", "Ontime"))

    # เพิ่มที่นั่งในรถบัส
    bus1 = system.bus_list[0]
    bus1.add_seat_list(Seats("S001"))
    bus1.add_seat_list(Seats("S002"))
    bus1.add_seat_list(Seats("S003"))
    bus1.add_seat_list(Seats("S004"))
    bus1.add_seat_list(Seats("S005"))
    bus2 = system.bus_list[1]
    bus2.add_seat_list(Seats("W001"))
    bus2.add_seat_list(Seats("W002"))
    bus2.add_seat_list(Seats("W003"))
    bus2.add_seat_list(Seats("W004"))
    bus2.add_seat_list(Seats("W005"))
    bus3 = system.bus_list[2]
    bus3.add_seat_list(Seats("X001"))
    bus3.add_seat_list(Seats("X002"))
    bus3.add_seat_list(Seats("X003"))
    bus3.add_seat_list(Seats("X004"))
    bus3.add_seat_list(Seats("X005"))

    # เพิ่มสถานี
    system.add_station_list(Station(system.create_station_id(), "หมอชิต"))
    system.add_station_list(Station(system.create_station_id(), "รังสิต"))
    system.add_station_list(Station(system.create_station_id(), "บางปะอิน"))

    # เพิ่มเส้นทาง
    route1 = Route("Route 1 : หมอชิต รังสิต บางปะอิน")
    route1.add_station_list(system.station_list[0])
    route1.add_station_list(system.station_list[1])
    route1.add_station_list(system.station_list[2])
    system.add_route_list(route1)
    route2 = Route("Route 2 : บางปะอิน รังสิต หมอชิต")
    route2.add_station_list(system.station_list[2])
    route2.add_station_list(system.station_list[1])
    route2.add_station_list(system.station_list[0])
    system.add_route_list(route2)

    route_a = Route("Route 3 : เสาไห้ เขาใหญ่ โคราช บัวใหญ่ บ้านไผ่")
    route_b = Route("Route 4 : ขอนแก่น กุมภวาปี อุดรธานี เวียงคุก หนองคาย")

    # เพิ่มสถานีในเส้นทาง
    stations_a = ["เสาไห้", "เขาใหญ่", "โคราช", "บัวใหญ่", "บ้านไผ่"]
    for station_name in stations_a:
        route_a.add_station_list(Station(system.create_station_id(), station_name))
        system.add_station_list(Station(system.create_station_id(), station_name))

    stations_b = ["ขอนแก่น", "กุมภวาปี", "อุดรธานี", "เวียงคุก", "หนองคาย"]
    for station_name in stations_b:
        route_b.add_station_list(Station(system.create_station_id(), station_name))
        system.add_station_list(Station(system.create_station_id(), station_name))

    system.add_route_list(route_a)
    system.add_route_list(route_b)

    #เพิ่มตารางเดินทาง
    schedule1 = Schedule("S01", system.route_list[0], "7:00-9:00")
    schedule1.add_date_list("23/02/2025")
    schedule1.add_date_list("24/02/2025")
    schedule1.add_date_list("25/02/2025")
    system.add_schedule(schedule1)

    schedule2 = Schedule("S01", system.route_list[1], "15:00-17:00")
    schedule2.add_date_list("25/02/2025")
    schedule2.add_date_list("26/02/2025")
    schedule2.add_date_list("27/02/2025")
    system.add_schedule(schedule2)

    schedule_A = Schedule("A01", route_a, "08:00-12:00")
    schedule_B = Schedule("B01", route_b, "12:00-16:00")
    schedule_C = Schedule("A02", route_a, "16:00-20:00")
    system.add_schedule(schedule_A)
    system.add_schedule(schedule_B)
    system.add_schedule(schedule_C)

    # เพิ่มการเดินทาง
    system.add_travelling_list(Travelling("T001", system.bus_list[1], schedule1, system.search_driver()[0], "23/02/2025"))
    system.add_travelling_list(Travelling("T002", system.bus_list[2], schedule1, system.search_driver()[1], "24/02/2025"))
    system.add_travelling_list(Travelling("T003", system.bus_list[0], schedule1, system.search_driver()[2], "25/02/2025"))
    system.add_travelling_list(Travelling("T004", system.bus_list[0], schedule2, system.search_driver()[1], "24/02/2025"))
    system.add_travelling_list(Travelling("T005", system.bus_list[1], schedule2, system.search_driver()[2], "25/02/2025"))
    system.add_travelling_list(Travelling("T006", system.bus_list[2], schedule2, system.search_driver()[0], "26/02/2025"))


    # เพิ่มกำหนดการเดินทาง
    system.travelling_list[3].add_seat_list(TravellingSeats("S001"))
    system.travelling_list[3].add_seat_list(TravellingSeats("S002"))
    system.travelling_list[3].add_seat_list(TravellingSeats("S003"))
    system.travelling_list[3].add_seat_list(TravellingSeats("S004"))
    system.travelling_list[3].add_seat_list(TravellingSeats("S005"))
    system.travelling_list[3].add_seat_list(TravellingSeats("S006"))
    system.travelling_list[3].add_seat_list(TravellingSeats("S007"))
    system.travelling_list[3].add_seat_list(TravellingSeats("S008"))
    system.travelling_list[3].add_seat_list(TravellingSeats("S009"))
    system.travelling_list[3].add_seat_list(TravellingSeats("S010"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S001"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S002"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S003"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S004"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S005"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S006"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S007"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S008"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S009"))
    system.travelling_list[2].add_seat_list(TravellingSeats("S010"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W001"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W002"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W003"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W004"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W005"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W006"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W007"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W008"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W009"))
    system.travelling_list[4].add_seat_list(TravellingSeats("W010"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W001"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W002"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W003"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W004"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W005"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W006"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W007"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W008"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W009"))
    system.travelling_list[0].add_seat_list(TravellingSeats("W010"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X001"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X002"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X003"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X004"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X005"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X006"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X007"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X008"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X009"))
    system.travelling_list[1].add_seat_list(TravellingSeats("X010"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X001"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X002"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X003"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X004"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X005"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X006"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X007"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X008"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X009"))
    system.travelling_list[5].add_seat_list(TravellingSeats("X010"))

add_data()

member = None
origin_station = None
destination_station = None
travelling_gb = None
passenger_info = []
ticket_amount = 0
passenger_index = 0
selected_seat = []
total_price = 0
ticket_gb = None
new_date = None
new_travelling = None

manager = None
selected_travel = None
selected_schedule = None
travel_date = None
new_schedule = None
new_route = None

driver = None
