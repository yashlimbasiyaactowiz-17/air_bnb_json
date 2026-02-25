import json
from pydantic import BaseModel, Field
from typing import List, Optional ,Dict
import mysql.connector


class room_detais(BaseModel):
    Title : Optional[str]
    Nuber_of_Bedrooms: Optional[str]
    Nuber_of_Beds: Optional[str]
    Bathrooms: Optional[str]
    Max_Guest_Capacity: Optional[int]

class ratingdetail(BaseModel):
    category: Optional[str]
    rating: Optional[str]

class guest_detais(BaseModel):
    Total_Reviews: Optional[int]
    Ratings: Optional[float]

class hostdetails(BaseModel):
    HOST_NAME: Optional[str]
    USER_ID: Optional[str]
    HOST_REVIEWS: Optional[str]
    HOST_RATING: Optional[str]
    YEAR_OF_HOSTING: Optional[str]
    Image: Optional[str]
    Co_hosts: List[Dict] = Field(default_factory=list)

class airbnbmodel(BaseModel):
    name: Optional[str]
    id: Optional[str]
    image: List[str]
    address: Optional[str]
    description: Optional[str]
    guest_Reviews: guest_detais
    room_details: room_detais
    service: Dict[str, List[str]]
    host_details: hostdetails



path = input(r"Enter the file path or file name : ")
#path for json file r'C:\Users\yash.limbasiya\PycharmProjects\airbnb_json\air_bnb.json'  file name : air_bnb.json


def load_airbnb(filename):# this is json load function
    with open(filename, 'rb') as json_file:
        data = json.loads(json_file.read().decode('utf-8'))
        return data


def find_first_embed_name(data):
    # niobeClientData[0][1].data

    media_url_list = list()  # image url
    subtitle_add_list = list()  # adress list
    descr_list = list() # description list

    sec_section_path = (
        data["niobeClientData"][0][1]["data"]
        ['presentation']['stayProductDetailPage']
        ['sections']['sections']
    ) # sections _ sections path

    base_section = (
        data['niobeClientData'][0][1]['data']['presentation']
        ['stayProductDetailPage']['sections']
    ) # first secions path

    title_path = (
        base_section['sbuiData']['sectionConfiguration']
        ['root']['sections'][1]['sectionData']['title']
    ) # title acess path

    room_bad_details = (
        base_section['metadata']['seoFeatures']['ogTags']['ogTitle']
    ) # room details : title access path

     # variables
    embed_name = None
    embed_id = None
    review_count = None
    star_rating = None
    ratings_breakdown = []
    maxcap = []
    service_dict = {}
    description_string = ""

    for section_items in sec_section_path:  # sections [] -> acess after that part

        section_path = section_items.get('section')  # section path
        if not section_path:
            continue

        sec = section_items.get('section', {}) # max guest capacity find
        max_guest = sec.get('maxGuestCapacity')
        if max_guest:
            maxcap.append(max_guest)

        subtitle = section_path.get("subtitle")  # subtitle(Adress) path
        if subtitle:
            subtitle_add_list.append(subtitle)

        share_save_path = section_path.get("shareSave")  # share save path
        if share_save_path:
            embed_data = share_save_path.get("embedData", {})
            embed_name = embed_data.get("name")
            embed_id = embed_data.get("id")
            review_count = embed_data.get("reviewCount") # review count
            star_rating = embed_data.get("starRating") # star rating

        mediaItems_path = section_path.get("mediaItems") # access for images
        if mediaItems_path:
            for mediaItem in mediaItems_path:  # acces the image of the mediaurl.
                url = mediaItem.get('baseUrl')
                if url:
                    media_url_list.append(url)

        items_list = section_path.get("items", []) # descrition aceess part
        for description_items in items_list:
            html_path = description_items.get('html', {})
            htmltext_description = html_path.get("htmlText")
            if htmltext_description:
                descr_list.append(htmltext_description)

        description_string = " ".join(descr_list)

        ratings_list = section_path.get("ratings", []) # rating items acess part
        if ratings_list:
            for category in ratings_list:
                ratings_breakdown.append({
                    "category": category.get("label"),
                    "rating": category.get("localizedRating")
                })

        # services details
        amenities_data = section_path.get("seeAllAmenitiesGroups", [])

        if isinstance(amenities_data, dict):
            amenities_groups = amenities_data.get("amenitiesGroups", [])
        elif isinstance(amenities_data, list):
            amenities_groups = amenities_data
        else:
            amenities_groups = []

        for group in amenities_groups:
            group_title = group.get("title")
            amenities = group.get("amenities", [])

            service_list = []

            for amenity in amenities:
                name = amenity.get("title")
                if name:
                    service_list.append(name)

            if group_title and service_list:
                service_dict[group_title] = service_list



    # raw information for room details
    room_parts = room_bad_details.split("·") if room_bad_details else []

    nomber_of_badroom = room_parts[2] if len(room_parts) > 2 else None
    number_of_bed = room_parts[3] if len(room_parts) > 3 else None
    bathrooms = room_parts[4] if len(room_parts) > 4 else None
    max_guest_capacity = maxcap[1] if len(maxcap) > 1 else None

    # room details
    room_detais_data = {
        'Title': title_path,
        "Nuber_of_Bedrooms": nomber_of_badroom,
        "Nuber_of_Beds": number_of_bed,
        "Bathrooms": bathrooms,
        "Max_Guest_Capacity": max_guest_capacity,
    }

    # guest dict
    guest_review_detail = {
        'Total_Reviews': review_count,
        'Ratings': star_rating,
        "Ratigs_details": ratings_breakdown,
    }

    # host details

    hosted_details = {} # for store host details in ditionary

    for section_items in sec_section_path:

        section_path = section_items.get('section')
        if not section_path:
            continue

        card_data = section_path.get("cardData")

        if card_data:

            host_name = card_data.get("name")
            host_user_id = card_data.get("userId")
            host_image = card_data.get("profilePictureUrl")

            stats = card_data.get("stats", [])

            host_reviews = stats[0].get("value")
            host_rating = stats[1].get("value")
            year_hosting = stats[2].get("value")

            cohosts_list = []

            cohosts = section_path.get("cohosts", [])
            for cohost in cohosts:
                cohosts_list.append({
                    "Name": cohost.get("name"),
                    "Uid": cohost.get("userId"),
                    "Image": cohost.get("profilePictureUrl")
                })

            hosted_details = {
                "HOST_NAME": host_name,
                "USER_ID": host_user_id,
                "HOST_REVIEWS": host_reviews,
                "HOST_RATING": host_rating,
                "YEAR_OF_HOSTING": year_hosting,
                "Image": host_image,
                "Co_hosts": cohosts_list
            }

    # this is main dict that store scleton of the schema and data.
    return airbnbmodel(
        name=embed_name,
        id=embed_id,
        image=media_url_list,
        address=subtitle_add_list[1] if len(subtitle_add_list) > 1 else None,
        description=description_string,
        guest_Reviews=guest_review_detail,
        room_details=room_detais_data,
        service=service_dict,
        host_details=hosted_details
    )


def convert_json_dump(result):# created a function to convert the extracted data into json format and save it to a file
    with open("sceleton.json", "w") as file:
        json.dump(result.model_dump(), file, indent=4)

data = load_airbnb(path)
name = find_first_embed_name(data)
convert_json_dump(name)

print(name)



# database connection and table creation part
conn = mysql.connector.connect(
    host="localhost",
    user="root",          
    password="actowiz"     
)

cursor = conn.cursor()

# Database create creation queary and use
cursor.execute("CREATE DATABASE IF NOT EXISTS airbnb_data")
cursor.execute("USE airbnb_data")

# prperty table creation queary
cursor.execute("""
CREATE TABLE IF NOT EXISTS property (
    property_id VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255),
    address TEXT,
    description TEXT,
    total_reviews INT,
    rating FLOAT,
    images TEXT,
    services TEXT
)
""")

#  ROOM DETAILS TABLE 
cursor.execute("""
CREATE TABLE IF NOT EXISTS room_details (
    property_id VARCHAR(50),
    title VARCHAR(255),
    number_of_bedrooms VARCHAR(50),
    number_of_beds VARCHAR(50),
    bathrooms VARCHAR(100),
    max_guest_capacity INT,
    FOREIGN KEY (property_id) REFERENCES property(property_id)
)
""")

# HOST DETAILS TABLE 
cursor.execute("""
CREATE TABLE IF NOT EXISTS host_details (
    property_id VARCHAR(50),
    host_name VARCHAR(100),
    user_id VARCHAR(100),
    host_reviews INT,
    host_rating FLOAT,
    year_of_hosting INT,
    host_image TEXT,
    co_hosts TEXT,
    FOREIGN KEY (property_id) REFERENCES property(property_id)
)
""")



conn.commit()

print(" All 3 tables created successfully!")

# INSERT DATA 

result_dict = name.model_dump()

# proprty items insert
cursor.execute("""
INSERT INTO property
(property_id, name, address, description, total_reviews, rating, images, services)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
""", (
    result_dict["id"],
    result_dict["name"],
    result_dict["address"],
    result_dict["description"],
    result_dict["guest_Reviews"]["Total_Reviews"],
    result_dict["guest_Reviews"]["Ratings"],
    json.dumps(result_dict["image"]),          
    json.dumps(result_dict["service"])     
))


# room details insert
cursor.execute("""
INSERT INTO room_details
(property_id, title, number_of_bedrooms, number_of_beds, bathrooms, max_guest_capacity)
VALUES (%s, %s, %s, %s, %s, %s)
""", (
    result_dict["id"],
    result_dict["room_details"]["Title"],
    result_dict["room_details"]["Nuber_of_Bedrooms"],
    result_dict["room_details"]["Nuber_of_Beds"],
    result_dict["room_details"]["Bathrooms"],
    result_dict["room_details"]["Max_Guest_Capacity"]
))


# host details insert
cursor.execute("""
INSERT INTO host_details
(property_id, host_name, user_id, host_reviews, host_rating, year_of_hosting, host_image, co_hosts)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
""", (
    result_dict["id"],
    result_dict["host_details"]["HOST_NAME"],
    result_dict["host_details"]["USER_ID"],
    result_dict["host_details"]["HOST_REVIEWS"],
    result_dict["host_details"]["HOST_RATING"],
    result_dict["host_details"]["YEAR_OF_HOSTING"],
    result_dict["host_details"]["Image"],
    json.dumps(result_dict["host_details"]["Co_hosts"])   
))

conn.commit()

print(" Data Inserted Successfully!")

cursor.close()
conn.close()