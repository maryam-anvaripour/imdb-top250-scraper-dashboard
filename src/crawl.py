from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import re
from pathlib import Path
import pandas as pd

# CSVs are written to <repo>/data
OUTPUT_DIR = Path(__file__).resolve().parent.parent / 'data'

class imdb_fetcher:

    def __init__(self):
        self.top250_url = 'https://www.imdb.com/chart/top/?ref_=nv_mv_250'
        # table for movies
        self.movie = pd.DataFrame({'title': None, 'year': None, 'parental_guide': None, 'runtime': None, 'gross_us_canada': None},
                                  index = pd.Index([], name = 'movie_id'))
        # table for cast name
        self.cast = pd.DataFrame({'name': None}, index = pd.Index([], name = 'cast_id'))
        # table to keep the relation of casts and movies
        self.cast_movie = pd.DataFrame({'cast_id': None, 'movie_id': None, 'role': None}, index = [])
        # table to keep the relation of genres and movies
        self.movie_genre = pd.DataFrame({'movie_id': None, 'genre': None}, index = [])

    def fetch_top250(self):
        # creating driver and loading page
        driver = webdriver.Chrome()

        driver.get('https://www.imdb.com/chart/top/?ref_=nv_mv_250')

        # try until page loads correctly
        num_steps = 0
        while num_steps < 10:
            try:
                elements = WebDriverWait(driver, 10).until(EC.presence_of_all_elements_located((By.CLASS_NAME, 'ipc-title-link-wrapper')))
                break
            except:
                driver.get('https://www.imdb.com/chart/top/?ref_=nv_mv_250')

        movie_ids = []

        for movie in elements[:-1]:
            movie_id = re.search('\d+', movie.get_attribute('href'))[0]
            movie_ids.append(movie_id)

        # fetching each movie
        for movie_id in movie_ids:

            self.movie.loc[movie_id] = None
            
            driver.get(f'https://www.imdb.com/title/tt{movie_id}')

            self.fetch_movie(driver, movie_id)

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        self.movie.to_csv(OUTPUT_DIR / 'movie.csv')
        self.cast.to_csv(OUTPUT_DIR / 'cast.csv')
        self.cast_movie.to_csv(OUTPUT_DIR / 'cast_movie.csv', index = False)
        self.movie_genre.to_csv(OUTPUT_DIR / 'movie_genre.csv', index = False)

    def fetch_movie(self, driver, movie_id):
        # extracting items
        title = WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.CLASS_NAME, 'hero__primary-text'))).text
        year = WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH,
                                                '//*[@id="__next"]/main/div/section[1]/section/div[3]/section/section/div[2]/div[1]/ul/li[1]/a'))).text
        try:
            parental_guide = WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, '//*[@id="__next"]/main/div/section[1]/section/div[3]/section/section/div[2]/div[1]/ul/li[2]/a'))).text
        except:
            parental_guide = None

        try:
            runtime = WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH,
                                                      '//*[@id="__next"]/main/div/section[1]/section/div[3]/section/section/div[2]/div[1]/ul/li[3]'))).text
        except:
            runtime = WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH,
                                                      '//*[@id="__next"]/main/div/section[1]/section/div[3]/section/section/div[2]/div[1]/ul/li[2]'))).text

        try:
            gross_us_canada = driver.find_element(By.CSS_SELECTOR, '[data-testid="title-boxoffice-grossdomestic"]').text.split('\n')[1]
        except:
            gross_us_canada = None

        # inserting into datasets
        self.movie.loc[movie_id, 'title'] = title
        self.movie.loc[movie_id, 'year'] = year
        self.movie.loc[movie_id, 'parental_guide'] = parental_guide
        self.movie.loc[movie_id, 'runtime'] = runtime
        self.movie.loc[movie_id, 'gross_us_canada'] = gross_us_canada
        # extracting genres
        genres = driver.find_element(By.XPATH,'//*[@id="__next"]/main/div/section[1]/section/div[3]/section/section/div[3]/div[2]/div[1]/section/div[1]/div[2]').text
        genres = genres.split('\n')
        # inserting into datasets
        for genre in genres:
            self.movie_genre = pd.concat([self.movie_genre, pd.DataFrame({'movie_id': [movie_id], 'genre': [genre]})], axis=0, ignore_index=True)

        # extracting and inserting casts
        director = driver.find_element(By.XPATH, '//*[@id="__next"]/main/div/section[1]/section/div[3]/section/section/div[3]/div[2]/div[2]/div[2]/ul/li[1]/div')
        director = director.get_attribute('innerHTML')
        director = re.findall('name/nm(\d+)/\?ref_=\w*">(\w*\.*\s*\w*\.*\s*\w*\.*\w*\.*\s*\w*)', director)

        for director_id, director_name in director:

            if director_id not in self.cast.index:
                self.cast.loc[director_id, 'name'] = director_name

            self.cast_movie = pd.concat([self.cast_movie, pd.DataFrame({'movie_id': [movie_id], 'cast_id': [director_id], 'role': ['director']})], axis=0, ignore_index=True)
            

        writer = driver.find_element(By.XPATH, '//*[@id="__next"]/main/div/section[1]/section/div[3]/section/section/div[3]/div[2]/div[2]/div[2]/ul/li[2]/div')
        writer = writer.get_attribute('innerHTML')
        writer = re.findall('name/nm(\d+)/\?ref_=\w*">(\w*\.*\s*\w*\.*\s*\w*\.*\w*\.*\s*\w*)', writer)

        for writer_id, writer_name in writer:

            if writer_id not in self.cast.index:
                self.cast.loc[writer_id, 'name'] = writer_name

            self.cast_movie = pd.concat([self.cast_movie, pd.DataFrame({'movie_id': [movie_id], 'cast_id': [writer_id], 'role': ['writer']})], axis=0, ignore_index=True)

        stars = driver.find_element(By.XPATH, '//*[@id="__next"]/main/div/section[1]/section/div[3]/section/section/div[3]/div[2]/div[2]/div[2]/ul/li[3]/div')
        stars = stars.get_attribute('innerHTML')
        stars = re.findall('name/nm(\d+)/\?ref_=\w*">(\w*\.*\s*\w*\.*\s*\w*\.*\w*\.*\s*\w*)', stars)

        for star_id, star_name in stars:

            if star_id not in self.cast.index:
                self.cast.loc[star_id, 'name'] = star_name

            self.cast_movie = pd.concat([self.cast_movie, pd.DataFrame({'movie_id': [movie_id], 'cast_id': [star_id], 'role': ['star']})], axis=0, ignore_index=True)

if __name__ == '__main__':
    crawler = imdb_fetcher()
    crawler.fetch_top250()
