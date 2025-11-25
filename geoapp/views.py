import random
import requests
from django.shortcuts import render
from .forms import ContinentForm
from pymongo import MongoClient
import os

# MongoDB connection
MONGO_HOST = "mongodb://172.31.71.137:27017/?directConnection=true"
client = MongoClient(MONGO_HOST)
db = client['geo_weather']
collection = db['history']


def continent_form(request):
    form = ContinentForm()
    return render(request, 'continent_form.html', {'form': form})


def search_results(request):
    if request.method == 'POST':
        form = ContinentForm(request.POST)

        if form.is_valid():
            continent = form.cleaned_data['continent']

            # REST Countries API
            url = f"https://restcountries.com/v3.1/region/{continent}"
            countries_response = requests.get(url)

            try:
                countries = countries_response.json()
            except:
                return render(request, "search_results.html", {
                    'error': "Error retrieving country data."
                })

            # Select 5 random countries with capitals
            valid_countries = [c for c in countries if "capital" in c]

            if len(valid_countries) < 5:
                return render(request, "search_results.html", {
                    'error': "Not enough countries with valid capitals."
                })

            selected = random.sample(valid_countries, 5)

            api_key = "66f396c53abf0053cbec123c31f70b28"
            results = []
            for country in selected:
                name = country["name"]["common"]
                capital = country["capital"][0]

                # Weather API
                weather_url = f"https://api.openweathermap.org/data/2.5/weather?q={capital}&appid={api_key}&units=metric"
                weather_response = requests.get(weather_url)

                try:
                    weather_data = weather_response.json()
                    temp = weather_data["main"]["temp"]
                    desc = weather_data["weather"][0]["description"]
                except:
                    temp = "N/A"
                    desc = "Weather unavailable"

                results.append({
                    "country": name,
                    "capital": capital,
                    "temperature": temp,
                    "description": desc,
                })

            # Save search to MongoDB
            record = {
                "continent": continent,
                "results": results
            }
            collection.insert_one(record)

            return render(request, 'search_results.html', {
                'continent': continent,
                'results': results
            })

    else:
        form = ContinentForm()

    return render(request, 'continent_form.html', {'form': form})


def history(request):
    records = list(collection.find().sort("_id", -1))
    return render(request, 'history.html', {'records': records})

