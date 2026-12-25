"""Curated movie dataset and deterministic collaborative rating matrix."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List
import numpy as np


@dataclass(frozen=True)
class MovieRecord:
    id: int
    title: str
    year: int
    genres: List[str]
    director: str
    cast: List[str]
    keywords: List[str]
    overview: str
    tagline: str
    runtime: int
    vote_average: float
    popularity: float
    accent_color: str


MOVIES: List[MovieRecord] = [
    MovieRecord(
        id=1, title="Inception", year=2010, genres=["Sci-Fi", "Action", "Thriller"],
        director="Christopher Nolan", cast=["Leonardo DiCaprio", "Joseph Gordon-Levitt", "Elliot Page", "Tom Hardy"],
        keywords=["dream", "subconscious", "heist", "time dilation", "mind-bending", "memory"],
        overview="A thief who steals corporate secrets through dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O.",
        tagline="Your mind is the scene of the crime.", runtime=148, vote_average=8.4, popularity=98.0, accent_color="#3b82f6"
    ),
    MovieRecord(
        id=2, title="Interstellar", year=2014, genres=["Sci-Fi", "Drama", "Adventure"],
        director="Christopher Nolan", cast=["Matthew McConaughey", "Anne Hathaway", "Jessica Chastain", "Michael Caine"],
        keywords=["space", "wormhole", "relativity", "time dilation", "father daughter", "survival"],
        overview="A team of explorers travel through a wormhole in space in an attempt to ensure humanity's survival as Earth becomes uninhabitable.",
        tagline="Mankind was born on Earth. It was never meant to die here.", runtime=169, vote_average=8.4, popularity=96.5, accent_color="#6366f1"
    ),
    MovieRecord(
        id=3, title="The Dark Knight", year=2008, genres=["Action", "Crime", "Drama"],
        director="Christopher Nolan", cast=["Christian Bale", "Heath Ledger", "Aaron Eckhart", "Gary Oldman"],
        keywords=["vigilante", "chaos", "gotham", "superhero", "moral dilemma", "crime syndicate"],
        overview="Batman raises the stakes in his war on crime as the Joker wreaks havoc and chaos on the people of Gotham.",
        tagline="Why so serious?", runtime=152, vote_average=8.5, popularity=97.5, accent_color="#1e293b"
    ),
    MovieRecord(
        id=4, title="Arrival", year=2016, genres=["Sci-Fi", "Drama", "Mystery"],
        director="Denis Villeneuve", cast=["Amy Adams", "Jeremy Renner", "Forest Whitaker", "Michael Stuhlbarg"],
        keywords=["linguistics", "alien", "time perception", "grief", "first contact", "memory"],
        overview="A linguist works with the military to communicate with alien lifeforms after twelve mysterious spacecraft appear around the world.",
        tagline="Why are they here?", runtime=116, vote_average=7.9, popularity=88.0, accent_color="#0f766e"
    ),
    MovieRecord(
        id=5, title="Blade Runner 2049", year=2017, genres=["Sci-Fi", "Drama", "Mystery"],
        director="Denis Villeneuve", cast=["Ryan Gosling", "Harrison Ford", "Ana de Armas", "Jared Leto"],
        keywords=["cyberpunk", "android", "identity", "dystopia", "noir", "memory"],
        overview="Young Blade Runner K's discovery of a long-buried secret leads him to track down former Blade Runner Rick Deckard.",
        tagline="The key to the future is finally unearthed.", runtime=164, vote_average=8.0, popularity=89.5, accent_color="#ea580c"
    ),
    MovieRecord(
        id=6, title="Dune", year=2021, genres=["Sci-Fi", "Adventure", "Drama"],
        director="Denis Villeneuve", cast=["Timothee Chalamet", "Rebecca Ferguson", "Oscar Isaac", "Zendaya"],
        keywords=["desert planet", "prophecy", "empire", "politics", "epic", "spice"],
        overview="Paul Atreides, a brilliant and gifted young man born into a great destiny, must travel to the most dangerous planet in the universe.",
        tagline="Beyond fear, destiny awaits.", runtime=155, vote_average=8.0, popularity=94.0, accent_color="#d97706"
    ),
    MovieRecord(
        id=7, title="Ex Machina", year=2014, genres=["Sci-Fi", "Thriller", "Drama"],
        director="Alex Garland", cast=["Domhnall Gleeson", "Alicia Vikander", "Oscar Isaac", "Sonoya Mizuno"],
        keywords=["artificial intelligence", "turing test", "isolation", "manipulation", "consciousness"],
        overview="A young programmer is selected to participate in a ground-breaking experiment in synthetic intelligence by evaluating the human qualities of a humanoid A.I.",
        tagline="There is nothing more human than the will to survive.", runtime=108, vote_average=7.7, popularity=84.0, accent_color="#ef4444"
    ),
    MovieRecord(
        id=8, title="The Matrix", year=1999, genres=["Sci-Fi", "Action"],
        director="Lana Wachowski", cast=["Keanu Reeves", "Laurence Fishburne", "Carrie-Anne Moss", "Hugo Weaving"],
        keywords=["simulation", "cyberpunk", "rebellion", "martial arts", "virtual reality", "hacker"],
        overview="A computer hacker learns from mysterious rebels about the true nature of his reality and his role in the war against its controllers.",
        tagline="Welcome to the Real World.", runtime=136, vote_average=8.2, popularity=95.0, accent_color="#16a34a"
    ),
    MovieRecord(
        id=9, title="Everything Everywhere All at Once", year=2022, genres=["Sci-Fi", "Adventure", "Comedy", "Action"],
        director="Daniel Kwan", cast=["Michelle Yeoh", "Stephanie Hsu", "Ke Huy Quan", "Jamie Lee Curtis"],
        keywords=["multiverse", "family", "absurdist", "martial arts", "existentialism", "mother daughter"],
        overview="An aging Chinese immigrant is swept up in an insane adventure where she alone can save existence by exploring other universes.",
        tagline="The universe is so much bigger than you realize.", runtime=139, vote_average=7.8, popularity=91.0, accent_color="#ec4899"
    ),
    MovieRecord(
        id=10, title="Parasite", year=2019, genres=["Thriller", "Drama", "Comedy"],
        director="Bong Joon-ho", cast=["Song Kang-ho", "Lee Sun-kyun", "Cho Yeo-jeong", "Choi Woo-shik"],
        keywords=["class divide", "satire", "con artist", "social commentary", "twist", "family"],
        overview="Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.",
        tagline="Act like you own the place.", runtime=132, vote_average=8.5, popularity=96.0, accent_color="#10b981"
    ),
    MovieRecord(
        id=11, title="Knives Out", year=2019, genres=["Mystery", "Comedy", "Crime"],
        director="Rian Johnson", cast=["Daniel Craig", "Ana de Armas", "Chris Evans", "Jamie Lee Curtis"],
        keywords=["whodunit", "detective", "inheritance", "mansion", "twist", "ensemble"],
        overview="A detective investigates the death of a patriarch of an eccentric, combative family.",
        tagline="Hell, any of them could have done it.", runtime=130, vote_average=7.9, popularity=89.0, accent_color="#b45309"
    ),
    MovieRecord(
        id=12, title="Gone Girl", year=2014, genres=["Thriller", "Mystery", "Drama"],
        director="David Fincher", cast=["Ben Affleck", "Rosamund Pike", "Neil Patrick Harris", "Carrie Coon"],
        keywords=["missing person", "media circus", "marriage", "manipulation", "twist", "noir"],
        overview="With his wife's disappearance having become the focus of an intense media circus, a man sees the spotlight turned on him.",
        tagline="You don't know what you've got 'til it's...", runtime=149, vote_average=7.9, popularity=87.5, accent_color="#475569"
    ),
    MovieRecord(
        id=13, title="Se7en", year=1995, genres=["Crime", "Mystery", "Thriller"],
        director="David Fincher", cast=["Brad Pitt", "Morgan Freeman", "Gwyneth Paltrow", "Kevin Spacey"],
        keywords=["serial killer", "detective", "noir", "rain", "seven deadly sins", "dark"],
        overview="Two detectives, a rookie and a veteran, hunt a serial killer who uses the seven deadly sins as his motives.",
        tagline="Seven deadly sins. Seven ways to die.", runtime=127, vote_average=8.4, popularity=92.0, accent_color="#78350f"
    ),
    MovieRecord(
        id=14, title="Zodiac", year=2007, genres=["Crime", "Mystery", "Drama"],
        director="David Fincher", cast=["Jake Gyllenhaal", "Mark Ruffalo", "Robert Downey Jr.", "Chloe Sevigny"],
        keywords=["serial killer", "journalism", "obsession", "investigation", "1970s", "true crime"],
        overview="In the late 1960s/early 1970s, a San Francisco cartoonist becomes an amateur detective obsessed with tracking down the Zodiac Killer.",
        tagline="There's more than one way to lose your life to a killer.", runtime=157, vote_average=7.5, popularity=80.0, accent_color="#ca8a04"
    ),
    MovieRecord(
        id=15, title="Prisoners", year=2013, genres=["Thriller", "Crime", "Drama"],
        director="Denis Villeneuve", cast=["Hugh Jackman", "Jake Gyllenhaal", "Viola Davis", "Paul Dano"],
        keywords=["kidnapping", "detective", "vigilante", "moral ambiguity", "suspense", "dark"],
        overview="When Keller Dover's daughter and her friend go missing, he takes matters into his own hands as the police pursue multiple leads.",
        tagline="Every moment matters.", runtime=153, vote_average=8.1, popularity=86.0, accent_color="#334155"
    ),
    MovieRecord(
        id=16, title="Shutter Island", year=2010, genres=["Mystery", "Thriller", "Drama"],
        director="Martin Scorsese", cast=["Leonardo DiCaprio", "Mark Ruffalo", "Ben Kingsley", "Michelle Williams"],
        keywords=["asylum", "detective", "psychological", "twist", "memory", "island"],
        overview="In 1954, a U.S. Marshal investigates the disappearance of a murderer who escaped from a hospital for the criminally insane.",
        tagline="Some places never let you go.", runtime=138, vote_average=8.2, popularity=90.0, accent_color="#1d4ed8"
    ),
    MovieRecord(
        id=17, title="Memento", year=2000, genres=["Mystery", "Thriller"],
        director="Christopher Nolan", cast=["Guy Pearce", "Carrie-Anne Moss", "Joe Pantoliano"],
        keywords=["amnesia", "nonlinear", "revenge", "memory", "polaroid", "twist"],
        overview="A man with short-term memory loss attempts to track down his wife's murderer using notes and tattoos.",
        tagline="Some memories are best forgotten.", runtime=113, vote_average=8.2, popularity=85.5, accent_color="#64748b"
    ),
    MovieRecord(
        id=18, title="The Prestige", year=2006, genres=["Drama", "Mystery", "Sci-Fi"],
        director="Christopher Nolan", cast=["Christian Bale", "Hugh Jackman", "Scarlett Johansson", "Michael Caine"],
        keywords=["magic", "rivalry", "obsession", "twist", "victorian", "illusion"],
        overview="After a tragic accident, two stage magicians in 1890s London engage in a battle to create the ultimate illusion.",
        tagline="Are you watching closely?", runtime=130, vote_average=8.2, popularity=88.5, accent_color="#9333ea"
    ),
    MovieRecord(
        id=19, title="Spirited Away", year=2001, genres=["Animation", "Fantasy", "Adventure"],
        director="Hayao Miyazaki", cast=["Rumi Hiiragi", "Miyu Irino", "Mari Natsuki"],
        keywords=["spirits", "coming of age", "bathhouse", "magic", "studio ghibli", "fantasy world"],
        overview="During her family's move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by gods, witches, and spirits.",
        tagline="The tunnel led Chihiro to a mysterious town.", runtime=125, vote_average=8.5, popularity=94.5, accent_color="#0d9488"
    ),
    MovieRecord(
        id=20, title="Princess Mononoke", year=1997, genres=["Animation", "Fantasy", "Adventure"],
        director="Hayao Miyazaki", cast=["Yoji Matsuda", "Yuriko Ishida", "Yuko Tanaka"],
        keywords=["nature", "ecology", "spirits", "forest", "studio ghibli", "war"],
        overview="On a journey to find the cure for a Tatarigami's curse, Ashitaka finds himself in the middle of a war between the forest gods and a mining colony.",
        tagline="The fate of the world rests on the courage of one warrior.", runtime=134, vote_average=8.3, popularity=87.0, accent_color="#15803d"
    ),
    MovieRecord(
        id=21, title="Your Name", year=2016, genres=["Animation", "Romance", "Drama", "Fantasy"],
        director="Makoto Shinkai", cast=["Ryunosuke Kamiki", "Mone Kamishiraishi"],
        keywords=["body swap", "time", "comet", "fate", "longing", "anime"],
        overview="Two strangers find themselves linked in a bizarre way when they begin swapping bodies across time and distance.",
        tagline="I'm searching for you, someone I've never met.", runtime=106, vote_average=8.5, popularity=91.5, accent_color="#2563eb"
    ),
    MovieRecord(
        id=22, title="Spider-Man: Into the Spider-Verse", year=2018, genres=["Animation", "Action", "Adventure", "Sci-Fi"],
        director="Bob Persichetti", cast=["Shameik Moore", "Jake Johnson", "Hailee Steinfeld", "Mahershala Ali"],
        keywords=["multiverse", "superhero", "coming of age", "comic book", "brooklyn", "stylized"],
        overview="Teen Miles Morales becomes the Spider-Man of his universe and must join with five spider-powered individuals from other dimensions.",
        tagline="More than one wears the mask.", runtime=117, vote_average=8.4, popularity=95.5, accent_color="#dc2626"
    ),
    MovieRecord(
        id=23, title="Spider-Man: Across the Spider-Verse", year=2023, genres=["Animation", "Action", "Adventure", "Sci-Fi"],
        director="Joaquim Dos Santos", cast=["Shameik Moore", "Hailee Steinfeld", "Oscar Isaac", "Brian Tyree Henry"],
        keywords=["multiverse", "superhero", "destiny", "stylized", "sequel"],
        overview="Miles Morales catapults across the multiverse, where he encounters a team of Spider-People charged with protecting its very existence.",
        tagline="It's how you wear the mask that matters.", runtime=140, vote_average=8.4, popularity=95.0, accent_color="#e11d48"
    ),
    MovieRecord(
        id=24, title="WALL-E", year=2008, genres=["Animation", "Sci-Fi", "Adventure"],
        director="Andrew Stanton", cast=["Ben Burtt", "Elissa Knight", "Jeff Garlin"],
        keywords=["robot", "space", "ecology", "love story", "dystopia", "pixar"],
        overview="In the distant future, a small waste-collecting robot inadvertently embarks on a space journey that will ultimately decide the fate of mankind.",
        tagline="After 700 years of doing what he was built for, he'll discover what he was meant for.", runtime=98, vote_average=8.1, popularity=88.0, accent_color="#eab308"
    ),
    MovieRecord(
        id=25, title="Coco", year=2017, genres=["Animation", "Fantasy", "Drama"],
        director="Lee Unkrich", cast=["Anthony Gonzalez", "Gael Garcia Bernal", "Benjamin Bratt"],
        keywords=["music", "family", "afterlife", "memory", "pixar", "tradition"],
        overview="Aspiring musician Miguel enters the Land of the Dead to find his great-great-grandfather, a legendary singer.",
        tagline="The celebration of a lifetime.", runtime=105, vote_average=8.2, popularity=89.0, accent_color="#f97316"
    ),
    MovieRecord(
        id=26, title="The Shawshank Redemption", year=1994, genres=["Drama", "Crime"],
        director="Frank Darabont", cast=["Tim Robbins", "Morgan Freeman", "Bob Gunton"],
        keywords=["prison", "hope", "friendship", "escape", "wrongful conviction", "redemption"],
        overview="Over the course of several years, two convicts form a friendship, seeking consolation and, eventually, redemption through basic compassion.",
        tagline="Fear can hold you prisoner. Hope can set you free.", runtime=142, vote_average=8.7, popularity=97.0, accent_color="#b91c1c"
    ),
    MovieRecord(
        id=27, title="The Godfather", year=1972, genres=["Crime", "Drama"],
        director="Francis Ford Coppola", cast=["Marlon Brando", "Al Pacino", "James Caan", "Robert Duvall"],
        keywords=["mafia", "family", "power", "betrayal", "new york", "classic"],
        overview="The aging patriarch of an organized crime dynasty transfers control of his clandestine empire to his reluctant youngest son.",
        tagline="An offer you can't refuse.", runtime=175, vote_average=8.7, popularity=96.0, accent_color="#7f1d1d"
    ),
    MovieRecord(
        id=28, title="Goodfellas", year=1990, genres=["Crime", "Drama"],
        director="Martin Scorsese", cast=["Ray Liotta", "Robert De Niro", "Joe Pesci", "Lorraine Bracco"],
        keywords=["mafia", "rise and fall", "new york", "narration", "greed", "true crime"],
        overview="The story of Henry Hill and his life in the mob, covering his relationship with his wife Karen and his mob partners.",
        tagline="Three decades of life in the mafia.", runtime=145, vote_average=8.5, popularity=91.0, accent_color="#991b1b"
    ),
    MovieRecord(
        id=29, title="Pulp Fiction", year=1994, genres=["Crime", "Thriller", "Comedy"],
        director="Quentin Tarantino", cast=["John Travolta", "Uma Thurman", "Samuel L. Jackson", "Bruce Willis"],
        keywords=["nonlinear", "hitman", "dialogue", "briefcase", "anthology", "cult classic"],
        overview="The lives of two mob hitmen, a boxer, a gangster and his wife, and a pair of diner bandits intertwine in four tales of violence and redemption.",
        tagline="You won't know the facts until you've seen the fiction.", runtime=154, vote_average=8.5, popularity=95.0, accent_color="#f59e0b"
    ),
    MovieRecord(
        id=30, title="No Country for Old Men", year=2007, genres=["Crime", "Thriller", "Drama"],
        director="Joel Coen", cast=["Tommy Lee Jones", "Javier Bardem", "Josh Brolin", "Woody Harrelson"],
        keywords=["hitman", "desert", "cat and mouse", "fate", "texas", "neo-western"],
        overview="Violence and mayhem ensue after a hunter stumbles upon a drug deal gone wrong and more than two million dollars in cash near the Rio Grande.",
        tagline="There are no clean getaways.", runtime=122, vote_average=8.0, popularity=86.5, accent_color="#92400e"
    ),
    MovieRecord(
        id=31, title="Whiplash", year=2014, genres=["Drama", "Music"],
        director="Damien Chazelle", cast=["Miles Teller", "J.K. Simmons", "Melissa Benoist"],
        keywords=["jazz", "drums", "perfectionism", "obsession", "mentor", "ambition"],
        overview="A promising young drummer enrolls at a cut-throat music conservatory where his dreams of greatness are mentored by an abusive instructor.",
        tagline="The road to greatness can take you to the edge.", runtime=106, vote_average=8.4, popularity=92.5, accent_color="#d97706"
    ),
    MovieRecord(
        id=32, title="La La Land", year=2016, genres=["Romance", "Drama", "Music", "Comedy"],
        director="Damien Chazelle", cast=["Ryan Gosling", "Emma Stone", "John Legend"],
        keywords=["jazz", "los angeles", "ambition", "bittersweet", "musical", "dreams"],
        overview="While navigating their careers in Los Angeles, a pianist and an actress fall in love while attempting to reconcile their aspirations for the future.",
        tagline="Here's to the fools who dream.", runtime=128, vote_average=7.9, popularity=90.5, accent_color="#7c3aed"
    ),
    MovieRecord(
        id=33, title="Past Lives", year=2023, genres=["Romance", "Drama"],
        director="Celine Song", cast=["Greta Lee", "Teo Yoo", "John Magaro"],
        keywords=["childhood sweetheart", "fate", "reunion", "immigration", "bittersweet", "a24"],
        overview="Nora and Hae Sung, two deeply connected childhood friends, are wrested apart after Nora's family emigrates from South Korea.",
        tagline="What if this is a past life as well, and we are already something else to each other in our next life?", runtime=106, vote_average=7.8, popularity=84.5, accent_color="#38bdf8"
    ),
    MovieRecord(
        id=34, title="Eternal Sunshine of the Spotless Mind", year=2004, genres=["Romance", "Sci-Fi", "Drama"],
        director="Michel Gondry", cast=["Jim Carrey", "Kate Winslet", "Kirsten Dunst", "Mark Ruffalo"],
        keywords=["memory erasure", "breakup", "surreal", "nonlinear", "love", "dream"],
        overview="When their relationship turns sour, a couple undergoes a medical procedure to have each other erased from their memories forever.",
        tagline="You can erase someone from your mind. Getting them out of your heart is another story.", runtime=108, vote_average=8.1, popularity=87.5, accent_color="#0284c7"
    ),
    MovieRecord(
        id=35, title="Her", year=2013, genres=["Romance", "Sci-Fi", "Drama"],
        director="Spike Jonze", cast=["Joaquin Phoenix", "Scarlett Johansson", "Amy Adams", "Rooney Mara"],
        keywords=["artificial intelligence", "loneliness", "near future", "voice", "intimacy", "technology"],
        overview="In a near future, a lonely writer develops an unlikely relationship with an operating system designed to meet his every need.",
        tagline="A Spike Jonze love story.", runtime=126, vote_average=7.9, popularity=85.0, accent_color="#e11d48"
    ),
    MovieRecord(
        id=36, title="Before Sunrise", year=1995, genres=["Romance", "Drama"],
        director="Richard Linklater", cast=["Ethan Hawke", "Julie Delpy"],
        keywords=["vienna", "train", "conversation", "one night", "wanderlust", "youth"],
        overview="A young man and woman meet on a train in Europe, and wind up spending one evening together in Vienna.",
        tagline="Can the greatest romance of your life last only one night?", runtime=101, vote_average=8.0, popularity=82.0, accent_color="#fb7185"
    ),
    MovieRecord(
        id=37, title="The Grand Budapest Hotel", year=2014, genres=["Comedy", "Adventure", "Drama"],
        director="Wes Anderson", cast=["Ralph Fiennes", "Tony Revolori", "Saoirse Ronan", "Willem Dafoe"],
        keywords=["concierge", "symmetry", "heist", "quirky", "europe", "nostalgia"],
        overview="A writer encounters the owner of an aging high-class hotel, who tells him of his early years serving as a lobby boy in the hotel's glorious years.",
        tagline="A perfect holiday without leaving home.", runtime=100, vote_average=8.0, popularity=88.5, accent_color="#ec4899"
    ),
    MovieRecord(
        id=38, title="Moonrise Kingdom", year=2012, genres=["Comedy", "Romance", "Drama"],
        director="Wes Anderson", cast=["Jared Gilman", "Kara Hayward", "Bruce Willis", "Edward Norton"],
        keywords=["first love", "island", "scouts", "quirky", "1960s", "runaway"],
        overview="A pair of young lovers flee their New England town, which causes a local search party to fan out to find them.",
        tagline="A tormenting and surprising story of children and adults during the stormy days of the summer of 1965.", runtime=94, vote_average=7.7, popularity=79.0, accent_color="#eab308"
    ),
    MovieRecord(
        id=39, title="Get Out", year=2017, genres=["Horror", "Mystery", "Thriller"],
        director="Jordan Peele", cast=["Daniel Kaluuya", "Allison Williams", "Bradley Whitford", "Catherine Keener"],
        keywords=["social thriller", "hypnosis", "suburbia", "satire", "paranoia", "twist"],
        overview="A young African-American visits his white girlfriend's parents for the weekend, where his simmering uneasiness about their reception reaches a boiling point.",
        tagline="Just because you're invited, doesn't mean you're welcome.", runtime=104, vote_average=7.6, popularity=90.0, accent_color="#16a34a"
    ),
    MovieRecord(
        id=40, title="Hereditary", year=2018, genres=["Horror", "Mystery", "Drama"],
        director="Ari Aster", cast=["Toni Collette", "Alex Wolff", "Milly Shapiro", "Gabriel Byrne"],
        keywords=["grief", "family curse", "occult", "psychological", "a24", "dread"],
        overview="A grieving family is haunted by tragic and disturbing occurrences after the death of their secretive grandmother.",
        tagline="Every family tree hides a secret.", runtime=127, vote_average=7.3, popularity=85.5, accent_color="#451a03"
    ),
    MovieRecord(
        id=41, title="Midsommar", year=2019, genres=["Horror", "Drama", "Mystery"],
        director="Ari Aster", cast=["Florence Pugh", "Jack Reynor", "Will Poulter"],
        keywords=["cult", "sweden", "daylight horror", "breakup", "ritual", "a24"],
        overview="A couple travels to Northern Europe to visit a rural hometown's fabled Swedish mid-summer festival, which quickly devolves into an increasingly violent and bizarre competition.",
        tagline="Let the festivities begin.", runtime=148, vote_average=7.2, popularity=84.5, accent_color="#facc15"
    ),
    MovieRecord(
        id=42, title="A Quiet Place", year=2018, genres=["Horror", "Sci-Fi", "Thriller"],
        director="John Krasinski", cast=["Emily Blunt", "John Krasinski", "Millicent Simmonds"],
        keywords=["silence", "monsters", "family", "survival", "post-apocalyptic", "sound"],
        overview="In a post-apocalyptic world, a family is forced to live in silence while hiding from monsters with ultra-sensitive hearing.",
        tagline="If they hear you, they hunt you.", runtime=90, vote_average=7.4, popularity=87.0, accent_color="#dc2626"
    ),
    MovieRecord(
        id=43, title="Mad Max: Fury Road", year=2015, genres=["Action", "Adventure", "Sci-Fi"],
        director="George Miller", cast=["Tom Hardy", "Charlize Theron", "Nicholas Hoult"],
        keywords=["post-apocalyptic", "car chase", "desert", "rebellion", "practical effects", "high octane"],
        overview="In a post-apocalyptic wasteland, a woman rebels against a tyrannical ruler in search for her homeland with the aid of a group of female prisoners.",
        tagline="What a lovely day.", runtime=120, vote_average=7.6, popularity=91.0, accent_color="#ea580c"
    ),
    MovieRecord(
        id=44, title="John Wick", year=2014, genres=["Action", "Thriller", "Crime"],
        director="Chad Stahelski", cast=["Keanu Reeves", "Michael Nyqvist", "Alfie Allen", "Willem Dafoe"],
        keywords=["assassin", "revenge", "gun-fu", "underworld", "neon", "dog"],
        overview="An ex-hitman comes out of retirement to track down the gangsters that killed his dog and took everything from him.",
        tagline="Don't set him off.", runtime=101, vote_average=7.4, popularity=91.5, accent_color="#6366f1"
    ),
    MovieRecord(
        id=45, title="Top Gun: Maverick", year=2022, genres=["Action", "Drama"],
        director="Joseph Kosinski", cast=["Tom Cruise", "Miles Teller", "Jennifer Connelly", "Glen Powell"],
        keywords=["fighter pilot", "aviation", "mission", "legacy", "speed", "nostalgia"],
        overview="After thirty years, Maverick is still pushing the envelope as a top naval aviator, but must confront ghosts of his past when he leads TOP GUN's elite graduates on a mission.",
        tagline="Feel the need... The need for speed.", runtime=130, vote_average=8.2, popularity=94.5, accent_color="#0284c7"
    ),
    MovieRecord(
        id=46, title="The Social Network", year=2010, genres=["Drama"],
        director="David Fincher", cast=["Jesse Eisenberg", "Andrew Garfield", "Justin Timberlake", "Rooney Mara"],
        keywords=["startup", "facebook", "betrayal", "ambition", "lawsuit", "tech"],
        overview="As Harvard student Mark Zuckerberg creates the social networking site that would become known as Facebook, he is sued by the twins who claimed he stole their idea.",
        tagline="You don't get to 500 million friends without making a few enemies.", runtime=120, vote_average=7.4, popularity=86.0, accent_color="#1d4ed8"
    ),
    MovieRecord(
        id=47, title="Oppenheimer", year=2023, genres=["Drama", "History"],
        director="Christopher Nolan", cast=["Cillian Murphy", "Emily Blunt", "Matt Damon", "Robert Downey Jr."],
        keywords=["atomic bomb", "manhattan project", "physics", "biography", "moral weight", "imax"],
        overview="The story of American scientist J. Robert Oppenheimer and his role in the development of the atomic bomb.",
        tagline="The world forever changes.", runtime=180, vote_average=8.1, popularity=96.0, accent_color="#f97316"
    ),
    MovieRecord(
        id=48, title="The Truman Show", year=1998, genres=["Comedy", "Drama", "Sci-Fi"],
        director="Peter Weir", cast=["Jim Carrey", "Laura Linney", "Ed Harris", "Noah Emmerich"],
        keywords=["reality tv", "simulation", "surveillance", "freedom", "satire", "dome"],
        overview="An insurance salesman discovers his whole life is actually a reality TV show.",
        tagline="On the air. Unaware.", runtime=103, vote_average=8.1, popularity=89.5, accent_color="#38bdf8"
    ),
    MovieRecord(
        id=49, title="Portrait of a Lady on Fire", year=2019, genres=["Drama", "Romance", "History"],
        director="Celine Sciamma", cast=["Noemie Merlant", "Adele Haenel", "Luana Bajrami"],
        keywords=["painting", "18th century", "island", "forbidden love", "memory", "art"],
        overview="On an isolated island in Brittany at the end of the eighteenth century, a female painter is obliged to paint a wedding portrait of a young woman.",
        tagline="Don't regret. Remember.", runtime=122, vote_average=8.1, popularity=81.0, accent_color="#c2410c"
    ),
    MovieRecord(
        id=50, title="The Lord of the Rings: The Fellowship of the Ring", year=2001, genres=["Adventure", "Fantasy", "Action"],
        director="Peter Jackson", cast=["Elijah Wood", "Ian McKellen", "Viggo Mortensen", "Sean Astin"],
        keywords=["ring", "quest", "middle-earth", "fellowship", "magic", "epic"],
        overview="A meek Hobbit from the Shire and eight companions set out on a journey to destroy the powerful One Ring and save Middle-earth.",
        tagline="One ring to rule them all.", runtime=178, vote_average=8.4, popularity=95.0, accent_color="#ca8a04"
    ),
    MovieRecord(
        id=51, title="The Holdovers", year=2023, genres=["Comedy", "Drama"],
        director="Alexander Payne", cast=["Paul Giamatti", "Da'Vine Joy Randolph", "Dominic Sessa"],
        keywords=["boarding school", "christmas", "1970s", "loneliness", "found family", "warmth"],
        overview="A curmudgeonly instructor at a New England prep school is forced to remain on campus during Christmas break to babysit the handful of students with nowhere to go.",
        tagline="Discomfort and joy.", runtime=133, vote_average=7.7, popularity=83.0, accent_color="#b45309"
    ),
    MovieRecord(
        id=52, title="Anatomy of a Fall", year=2023, genres=["Thriller", "Mystery", "Drama"],
        director="Justine Triet", cast=["Sandra Huller", "Swann Arlaud", "Milo Machado Graner"],
        keywords=["courtroom", "marriage", "alps", "ambiguity", "investigation", "truth"],
        overview="A woman is suspected of her husband's murder, and their blind son faces a moral dilemma as the main witness.",
        tagline="Did she do it?", runtime=151, vote_average=7.7, popularity=84.0, accent_color="#475569"
    ),
    MovieRecord(
        id=53, title="Oldboy", year=2003, genres=["Drama", "Thriller", "Mystery", "Action"],
        director="Park Chan-wook", cast=["Choi Min-sik", "Yoo Ji-tae", "Kang Hye-jung"],
        keywords=["revenge", "captivity", "twist", "corridor fight", "korean cinema", "dark"],
        overview="After being kidnapped and imprisoned for fifteen years, Oh Dae-Su is released, only to find that he must find his captor in five days.",
        tagline="15 years of imprisonment, five days of vengeance.", runtime=120, vote_average=8.3, popularity=86.5, accent_color="#991b1b"
    ),
    MovieRecord(
        id=54, title="Memories of Murder", year=2003, genres=["Crime", "Drama", "Mystery", "Thriller"],
        director="Bong Joon-ho", cast=["Song Kang-ho", "Kim Sang-kyung", "Kim Roi-ha"],
        keywords=["serial killer", "rural", "investigation", "1980s", "korean cinema", "obsession"],
        overview="In a small Korean province in 1986, two detectives struggle with the case of multiple young women being found murdered by an unknown culprit.",
        tagline="Based on a true story.", runtime=132, vote_average=8.1, popularity=83.5, accent_color="#78716c"
    ),
    MovieRecord(
        id=55, title="In the Mood for Love", year=2000, genres=["Drama", "Romance"],
        director="Wong Kar-wai", cast=["Tony Leung", "Maggie Cheung"],
        keywords=["1960s", "hong kong", "longing", "restraint", "neighbors", "cinematography"],
        overview="Two neighbors form a strong bond after both suspect extramarital activities of their spouses, yet they agree to keep their bond platonic.",
        tagline="Feel the heat, keep the cool.", runtime=98, vote_average=8.1, popularity=82.5, accent_color="#be123c"
    ),
    MovieRecord(
        id=56, title="Dune: Part Two", year=2024, genres=["Sci-Fi", "Adventure", "Action"],
        director="Denis Villeneuve", cast=["Timothee Chalamet", "Zendaya", "Rebecca Ferguson", "Austin Butler"],
        keywords=["desert planet", "prophecy", "war", "revenge", "epic", "sandworm"],
        overview="Paul Atreides unites with Chani and the Fremen while seeking revenge against the conspirators who destroyed his family.",
        tagline="Long live the fighters.", runtime=166, vote_average=8.3, popularity=97.0, accent_color="#d97706"
    ),
    MovieRecord(
        id=57, title="The Batman", year=2022, genres=["Crime", "Mystery", "Action"],
        director="Matt Reeves", cast=["Robert Pattinson", "Zoe Kravitz", "Paul Dano", "Colin Farrell"],
        keywords=["detective", "noir", "gotham", "riddler", "vigilante", "rain"],
        overview="When a sadistic serial killer begins murdering key political figures in Gotham, Batman is forced to investigate the city's hidden corruption.",
        tagline="Unmask the truth.", runtime=176, vote_average=7.7, popularity=91.0, accent_color="#dc2626"
    ),
    MovieRecord(
        id=58, title="Sicario", year=2015, genres=["Action", "Crime", "Thriller"],
        director="Denis Villeneuve", cast=["Emily Blunt", "Benicio Del Toro", "Josh Brolin"],
        keywords=["cartel", "border", "fbi", "moral gray", "tension", "covert"],
        overview="An idealistic FBI agent is enlisted by a government task force to aid in the escalating war against drugs at the border area between the U.S. and Mexico.",
        tagline="The border is just another line to cross.", runtime=121, vote_average=7.4, popularity=85.5, accent_color="#b45309"
    ),
    MovieRecord(
        id=59, title="About Time", year=2013, genres=["Romance", "Comedy", "Drama", "Sci-Fi"],
        director="Richard Curtis", cast=["Domhnall Gleeson", "Rachel McAdams", "Bill Nighy"],
        keywords=["time travel", "family", "father son", "everyday life", "heartwarming", "love"],
        overview="At the age of 21, Tim discovers he can travel in time and change what happens and has happened in his own life.",
        tagline="A funny, heartwarming story about love and time.", runtime=123, vote_average=7.9, popularity=86.0, accent_color="#f59e0b"
    ),
    MovieRecord(
        id=60, title="The Silence of the Lambs", year=1991, genres=["Crime", "Drama", "Thriller", "Horror"],
        director="Jonathan Demme", cast=["Jodie Foster", "Anthony Hopkins", "Scott Glenn"],
        keywords=["fbi", "serial killer", "psychological", "profiling", "cannibal", "suspense"],
        overview="A young F.B.I. cadet must receive the help of an incarcerated and manipulative cannibal killer to help catch another serial killer.",
        tagline="To enter the mind of a killer she must challenge the mind of a madman.", runtime=118, vote_average=8.3, popularity=92.5, accent_color="#4c1d95"
    ),
]


def build_collaborative_matrix() -> tuple[np.ndarray, Dict[int, int], List[int]]:
    """
    Build a deterministic 150-user x 60-movie rating matrix (scale 1..5, 0 = unrated)
    modeling realistic viewer taste clusters for TruncatedSVD and item-item CF.
    """
    rng = np.random.default_rng(42)
    movie_ids = [m.id for m in MOVIES]
    id_to_idx = {mid: idx for idx, mid in enumerate(movie_ids)}
    n_movies = len(MOVIES)

    # Taste clusters (movie IDs that co-occur strongly in viewer histories)
    clusters = [
        # Cluster 0: Nolan / Cerebral Sci-Fi
        [1, 2, 3, 4, 5, 6, 7, 8, 17, 18, 47, 56],
        # Cluster 1: Fincher / Dark Mystery & Crime Thrillers
        [10, 12, 13, 14, 15, 16, 29, 30, 52, 53, 54, 58, 60],
        # Cluster 2: Animation & Heartfelt Fantasy
        [19, 20, 21, 22, 23, 24, 25, 9, 50],
        # Cluster 3: Indie Romance & Emotional Drama
        [31, 32, 33, 34, 35, 36, 48, 49, 51, 55, 59],
        # Cluster 4: Prestige Crime & Classics
        [3, 26, 27, 28, 29, 30, 46, 47, 57, 60],
        # Cluster 5: Elevated Horror & Tension
        [7, 15, 39, 40, 41, 42, 53, 60],
        # Cluster 6: High-Octane Action & Blockbusters
        [1, 3, 6, 8, 22, 23, 43, 44, 45, 50, 56, 57],
        # Cluster 7: Quirky Comedy & Whodunit
        [9, 10, 11, 32, 37, 38, 48, 51, 59],
    ]

    n_users = 160
    matrix = np.zeros((n_users, n_movies), dtype=np.float32)

    for u in range(n_users):
        primary = u % len(clusters)
        secondary = (u + rng.integers(1, len(clusters))) % len(clusters)

        # Rate 65-85% of primary cluster highly (4.0 - 5.0)
        for mid in clusters[primary]:
            if rng.random() < 0.78:
                matrix[u, id_to_idx[mid]] = float(rng.choice([4.0, 4.5, 5.0], p=[0.25, 0.35, 0.40]))

        # Rate 35-50% of secondary cluster moderately-highly (3.5 - 5.0)
        for mid in clusters[secondary]:
            idx = id_to_idx[mid]
            if matrix[u, idx] == 0 and rng.random() < 0.42:
                matrix[u, idx] = float(rng.choice([3.5, 4.0, 4.5, 5.0], p=[0.2, 0.35, 0.3, 0.15]))

        # Sprinkle a few random ratings (including lower ratings for realism)
        random_indices = rng.choice(n_movies, size=4, replace=False)
        for idx in random_indices:
            if matrix[u, idx] == 0:
                matrix[u, idx] = float(rng.choice([1.5, 2.0, 2.5, 3.0, 3.5, 4.0]))

    return matrix, id_to_idx, movie_ids
