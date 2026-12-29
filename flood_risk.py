import sys, json
from urllib import error, parse, request

CURRENT_HEAVY, CURRENT_MODERATE, HEAVY_DAY, AVG_HIGH, AVG_MODERATE,STRONG_WIND = 7.5, 2.5, 30, 30 ,15, 40 # rainfall details

def get_json(url, params): #Calls the API and returns the reply as a dictionary.
    with request.urlopen(url + "?" + parse.urlencode(params), timeout=10) as reply:
        return json.loads(reply.read().decode())

class Weather: #Parent class: gets live weather + past 7 days rainfall for a city.
    def __init__(self, city):
        geo = get_json("https://geocoding-api.open-meteo.com/v1/search", {"name": city, "count": 1})
        if "results" not in geo:
            raise ValueError("City '%s' not found." % city)
        place = geo["results"][0]
        data = get_json("https://api.open-meteo.com/v1/forecast", {
            "latitude": place["latitude"], "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
            "daily": "precipitation_sum", "past_days": 7, "forecast_days": 1,
            "timezone": "auto"})
        now = data["current"]
        self.city, self.time = place["name"], now["time"]
        self.temp, self.humidity = now["temperature_2m"], now["relative_humidity_2m"]
        self.rain, self.wind = now["precipitation"], now["wind_speed_10m"]
        self.dates = data["daily"]["time"][:7]          # the 7 past days
        self.past_rain = []
        for value in data["daily"]["precipitation_sum"][:7]:
            self.past_rain.append(0.0 if value is None else value)
        self.save()                     # record is stored when object is created

    def save(self): #Appends one line to the record file: city,time,weather,7 rainfall values.
        line = "self.city, self.time, self.temp, self.humidity, self.rain, self.wind"
        for value in self.past_rain:
            line += ",%.1f" % value
        with open("weather_records.txt", "a") as file:
            file.write(line + "\n")

    def show(self):
        print("\n===== CURRENT WEATHER =====")
        print("City        : %s" % self.city)
        print("Time        : %s" % self.time)
        print("Temperature : %.1f C" % self.temp)
        print("Humidity    : %.0f %%" % self.humidity)
        print("Rainfall    : %.1f mm" % self.rain)
        print("Wind speed  : %.1f km/h" % self.wind)

class RainfallAnalysis(Weather): #Child class: adds rainfall history and statistics.
    def show(self):
        super().show()                  # first print the weather
        rec = self.past_rain
        self.avg = sum(rec) / len(rec)
        print("\n===== RAINFALL HISTORY (past 7 days) =====")
        print("Date          Rainfall (mm)   vs Average")
        for i in range(len(rec)):
            print("%-12s %10.1f %13.1f" % (self.dates[i], rec[i], rec[i] - self.avg))
        print("\nTotal rainfall   : %.1f mm" % sum(rec))
        print("Average rainfall : %.1f mm/day" % self.avg)
        print("Maximum rainfall : %.1f mm on %s" % (max(rec), self.dates[rec.index(max(rec))]))
        print("Minimum rainfall : %.1f mm on %s" % (min(rec), self.dates[rec.index(min(rec))]))

class FloodRisk(RainfallAnalysis): #Grandchild class: adds the rule-based flood risk."""
    def show(self):
        super().show()                  # weather + rainfall analysis first
        rec, rules = self.past_rain, []     # each rule is (points, reason)
        if self.rain >= CURRENT_HEAVY:
            rules.append((3, "Heavy rain right now (%.1f mm)." % self.rain))
        elif self.rain >= CURRENT_MODERATE:
            rules.append((1, "Moderate rain right now (%.1f mm)." % self.rain))
        if self.avg >= AVG_HIGH:
            rules.append((3, "Very high average rainfall (%.1f mm/day)." % self.avg))
        elif self.avg >= AVG_MODERATE:
            rules.append((1, "Moderate average rainfall (%.1f mm/day)." % self.avg))
        if min(rec[-3:]) >= HEAVY_DAY:
            rules.append((3, "Last 3 days were all heavy rain days."))
        elif min(rec[-2:]) >= HEAVY_DAY:
            rules.append((2, "Last 2 days were both heavy rain days."))
        if self.wind >= STRONG_WIND:
            rules.append((1, "Strong wind (%.1f km/h)." % self.wind))

        score = 0
        for points, reason in rules:
            score += points
        category = "LOW RISK"
        if score >= 6:
            category = "HIGH RISK"
        elif score >= 3:
            category = "MODERATE RISK"
        print("\n===== FLOOD RISK ASSESSMENT =====")
        print("Risk category: %s" % category)
        for points, reason in rules:
            print("  - " + reason)
        if len(rules) == 0:
            print("  - No major risk factors found.")
        print("(Simple estimate only - NOT an official flood warning.)")

if len(sys.argv) > 1:                   # city from the command line
    city = sys.argv[1]
else:
    city = input("Enter city name: ").strip()

try:
    report = FloodRisk(city)            # fetches data and saves the record
    report.show()                       # prints all the output at once
    print("\nRecord saved in %s" % "weather_records.txt")
except ValueError as problem:           # city not found / unreadable reply
    print(problem)
except (error.URLError, TimeoutError):
    print("Could not connect to the weather service. Check your internet.")
except KeyError:
    print("The weather service sent incomplete data. Try again later.")
