# define libraries

import os
import pandas as pd
import wbdata
import plotly.express as px
from moviepy.editor import ImageSequenceClip
import numpy as np


#import data
indicator = {
    'SP.POP.TOTL': 'total_population',
    'NY.GDP.PCAP.CD': 'gdp_per_capita'
}


#fetch data for all countries
data = wbdata.get_dataframe(indicator)
data.reset_index(inplace=True)
data.rename(columns={'country': 'Country', 'date': 'Year'}, inplace=True)
data['Year'] = pd.to_numeric(data['Year'])


#Handle missing values
data['gdp_per_capita'] = data['gdp_per_capita'].fillna(0)
data['total_population'] = data['total_population'].fillna(0)


#Filter data for valid years
df = data[(data['Year'] <= 2023) & (data['Year'] >= 1960)]
df.sort_values(by='Year', inplace=True)


#Ensure no missing values in 'gdp_per_capita' and filter years from 2000 onwards
df_cleaned = df[(df["gdp_per_capita"].notna()) & (df["Year"] >= 1960)].copy()


# Define numeric bins and corresponding labels
bins = [0, 1000, 5000, 10000, 20000, 50000, float("inf")]
labels = ['<1k', '1k-5k', '5k-10k', '10k-20k', '20k-50k', '>50k']

# Categorize gdp_per_capita into bins
df_cleaned['gdp_category'] = pd.cut(
    df_cleaned['gdp_per_capita'],
    bins=bins,
    labels=labels,
    right=False
)

# # Define category order for consistency
# category_orders = {'gdp_category': labels}



# #Choose a qualitative color palatte
# colors = px.colors.qualitative.Set1[:len(labels)]
# if len(colors) < len(labels):
#     colors += px.colors.qualitative.Set2[:len(labels) - len(colors)]

# color_discrete_map = dict(zip(labels, colors))

#Directory to save frames
frames_dir = "choropleth_frames_map"
#remove if already exists
if os.path.exists(frames_dir):
    import shutil
    shutil.rmtree(frames_dir)
os.makedirs(frames_dir, exist_ok=True)


#Save each frame as an image
unique_years = sorted(df_cleaned['Year'].unique())
for i, year in enumerate(unique_years):
    #Filter data for the current year
    filtered_df = df_cleaned[df_cleaned["Year"] == year]
    #Create a Dataframe that contains all categories for the current year
    all_categories_df = pd.DataFrame({
        'Country': [None]*len(labels),
        'Year': [year]*len(labels),
        'gdp_per_capita': [None]*len(labels),
        'gdp_category': labels
    })

    #Combine filtered_df with all_categories_df
    filtered_df_with_all_categories = pd.concat([filtered_df, all_categories_df], ignore_index=True)

    #Create the choropleth map for the current year using 'gdp_category'
    frame_fig = px.choropleth(
        filtered_df_with_all_categories,
        locations='Country',
        color='gdp_per_capita',
        hover_name='Country',
        hover_data={'gdp_per_capita': True},
        locationmode='country names',
        color_continuous_scale="Viridis",
        labels={
            'gdp_category': 'GDP per capita (USD)',
            'gdp_per_capita': 'GDP per Capita'
        }
    )
    # frame_fig.update_layout(margin={"r":0, "t":0,"l":0,"b":0})
    frame_fig.update_geos(
        showcountries=True,
        countrycolor="grey",
        projection_type="natural earth"
    )

    #Adjust figure layout
    frame_fig.update_layout(
        #height=600,
        title_text=f"GDP Per Capita by Country - {int(year)}",
        title_x=0.5,
        title_y=0.98
    )


    #size of the img
    frame_fig.update_layout(
        width=1920,
        height=1080
    )

    #increase the font size of the title and legend
    frame_fig.update_layout(
        title_font_size=40,
        legend_title_font_size=34,
        legend_font_size=22
    )


    # add text annotation for the source
    frame_fig.add_annotation(
        text='''Source: World Bank Data\n
        Author: Saniya Khan\n''',
        xref="paper", yref="paper",
        x=0.99, y=0.05,
        showarrow=False,
        font=dict(size=20, color="grey")
    )


    #Save the frame image using Kaleido
    frame_filename = os.path.join(frames_dir, f"frame_{i:03d}.png")
    frame_fig.write_image(frame_filename, engine="kaleido", scale=2)


# collect img file paths
image_files = [
    os.path.join(frames_dir, f)
    for f in sorted(os.listdir(frames_dir))
    if f.endswith('.png')
]

fps = 2.0


# Create the clip from image sequence
clip = ImageSequenceClip(image_files, fps=fps)

#Directory to save the video
output_dir = "./choropleth_map"
os.makedirs(output_dir, exist_ok=True)

# #Save as MP4

clip.write_videofile(
    os.path.join(output_dir, "project_choropleth_map.mp4"),
    fps=fps,
    codec="libx264",
    audio=False
)


fps= 1.0

#Create the clip from image sequence
clip = ImageSequenceClip(image_files, fps=fps)

#Save as GIF
clip.write_gif(
    os.path.join(output_dir, "project_choropleth_map.gif"),
    fps=fps
)
