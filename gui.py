import tkinter as tk
from tkinter import ttk
import webbrowser
from builtins import len

from spotify_api import login, load_playlist
from algorithm import (
    smart_shuffle,
    genre_playlist,
    create_playlist,
    get_user_playlists,
    allowed_genres)

sp = None
playlists = []

allowed_genres_shortened = [genre for genre in allowed_genres.keys()]

def load_playlists():
    global sp
    global playlists

    status_label.config(text="Připojuji se ke Spotify...")
    root.update()

    sp = login()

    status_label.config(text="Načítám playlisty...")
    root.update()

    playlists = get_user_playlists(sp)

    playlist_names = [
        playlist["name"]
        for playlist in playlists
    ]

    playlist_combo["values"] = playlist_names

    if playlist_names:
        playlist_combo.current(0)

    status_label.config(
        text=f"Načteno {len(playlists)} playlistů."
    )

def open_playlist(url):
    webbrowser.open(url)

def update_progress(current, total, progress_bar):
    progress = current / total * 100

    progress_bar["value"] = progress

    status_label.config(
        text=f"Shuffle: {current}/{total} skladeb ({progress:.1f} %)"
    )

    root.update_idletasks()

def create_genre_playlist(genre_entry,
                    allowed_genres,
                    load_button,
                    playlist_label,
                    playlist_combo,
                    name_playlist_label,
                    name_playlist,
                    create_genre_playlist_button,
                    proceed_button,
                    progress_bar,
                    end_program):
    
    selected_index = playlist_combo.current()
    
    if selected_index == -1:
        status_label.config(text="Nejdřív vyber playlist.")
        return

    selected_genre = genre_entry.current()
    
    if selected_genre == -1:
        status_label.config(text="Nejdřív vyber žánr.")
        return
    
    selected_playlist = playlists[selected_index]
    
    status_label.config(
        text=f"Načítám playlist: {selected_playlist['name']}"
    )
    status_label.lift()
    root.update()
    
    tracks, artists = load_playlist(
        sp,
        selected_playlist["id"]
    )
    
    status_label.config(
        text=f"Načteno {len(tracks)} skladeb. Spouštím shuffle..."
    )
    status_label.lift()

    load_button.pack_forget()
    playlist_label.pack_forget()
    playlist_combo.pack_forget()
    name_playlist_label.pack_forget()
    name_playlist.pack_forget()
    create_genre_playlist_button.pack_forget()
    proceed_button.pack_forget()
    genre_entry.pack_forget()

    root.update()
    
    tracks = genre_playlist(
        tracks,
        genre_entry.get(),
        allowed_genres,
        progress_callback=lambda current, total:
            update_progress(
                current,
                total,
                progress_bar
                ),
        root=root
        )

    status_label.pack_forget()
    progress_bar.pack(pady=10, side="bottom")
    status_label.pack(side="bottom", pady=10)
    
    status_label.config(
        text="Shuffle dokončen! Vytvářím playlist..."
    )
    status_label.lift()
    root.update_idletasks()
    
    playlist = create_playlist(sp, tracks, name=name_playlist.get())
   
    status_label.config(
        text="Playlist úspěšně vytvořen!"
    )
    status_label.lift()
    root.update_idletasks()
    open_playlist_button = ttk.Button(
            frame,
            style="My.TButton",
            text="Otevřít playlist ve Spotify",
            command=lambda: open_playlist(
                playlist["external_urls"]["spotify"]
            )
        )
    open_playlist_button.pack(pady=10)
    
    new_shuffle_button = ttk.Button(
        frame,
        style="My.TButton",
        text="Nový shuffle",
        command=lambda: reset_options(
            status_label=status_label,
            end_program=end_program,
            open_playlist_button=open_playlist_button,
            new_shuffle_button=new_shuffle_button,
            progress_bar=progress_bar
            )
        )
    new_shuffle_button.pack(pady=10)

def start_shuffle(
    shuffle_option_artist,
    shuffle_option_language,
    shuffle_option_genre,
    load_button,
    playlist_label,
    playlist_combo,
    name_playlist_label,
    name_playlist,
    proceed_button,
    shuffle_button,
    progress_bar,
    end_program
    ):

    selected_index = playlist_combo.current()

    if selected_index == -1:
        status_label.config(text="Nejdřív vyber playlist.")
        return

    selected_playlist = playlists[selected_index]

    status_label.config(
        text=f"Načítám playlist: {selected_playlist['name']}"
    )

    shuffle_button.pack_forget()
    shuffle_option_artist.pack_forget()
    shuffle_option_language.pack_forget()
    shuffle_option_genre.pack_forget()
    load_button.pack_forget()
    playlist_label.pack_forget()
    playlist_combo.pack_forget()
    name_playlist_label.pack_forget()
    name_playlist.pack_forget()
    proceed_button.pack_forget()

    root.update()

    tracks, artists = load_playlist(
        sp,
        selected_playlist["id"]
    )

    status_label.pack_forget()
    progress_bar.pack(pady=10, side="bottom")
    status_label.pack(side="bottom", pady=10)

    tracks = smart_shuffle(
        tracks,
        artist_shuffle=shuffle_option_artist.instate(['selected']),
        language_shuffle=shuffle_option_language.instate(['selected']),
        genre_shuffle=shuffle_option_genre.instate(['selected']),
        progress_callback=lambda current, total:
            update_progress(
                current,
                total,
                progress_bar
            ),
        root=root
    )
    
    root.update_idletasks()

    status_label.config(
        text="Shuffle dokončen! Vytvářím playlist..."
    )
    
    playlist = create_playlist(sp, tracks, name=name_playlist.get())

    status_label.config(
        text="Playlist úspěšně vytvořen!"
    )

    open_playlist_button = ttk.Button(
        frame,
        style="My.TButton",
        text="Otevřít playlist ve Spotify",
        command=lambda: open_playlist(
            playlist["external_urls"]["spotify"]
        )
    )
    open_playlist_button.pack(pady=10)

    new_shuffle_button = ttk.Button(
        frame,
        style="My.TButton",
        text="Nový shuffle",
        command=lambda: reset_options(
            status_label=status_label,
            shuffle_option_artist=shuffle_option_artist,
            shuffle_option_language=shuffle_option_language,
            shuffle_option_genre=shuffle_option_genre,
            shuffle_button=shuffle_button,
            end_program=end_program,
            open_playlist_button=open_playlist_button,
            new_shuffle_button=new_shuffle_button,
            progress_bar=progress_bar
        )
    )
    new_shuffle_button.pack(pady=10)

def reset_options(
        status_label=None,
        genre_combo=None,
        create_genre_playlist_button=None,
        shuffle_option_artist=None,
        shuffle_option_language=None,
        shuffle_option_genre=None,
        shuffle_button=None,
        end_program=None,
        open_playlist_button=None,
        new_shuffle_button=None,
        progress_bar=None
        ):
    
    if genre_combo:
        genre_combo.destroy()
    if create_genre_playlist_button:
        create_genre_playlist_button.destroy()
    if shuffle_option_artist:
        shuffle_option_artist.destroy()
    if shuffle_option_language:
        shuffle_option_language.destroy()
    if shuffle_option_genre:
        shuffle_option_genre.destroy()
    if shuffle_button:
        shuffle_button.destroy()
    if open_playlist_button:
        open_playlist_button.destroy()
    if new_shuffle_button:
        new_shuffle_button.destroy()
        status_label.pack_forget()
        status_label.pack(pady=10)
        load_playlists()
    if progress_bar:
        progress_bar.pack_forget()

    proceed_button.pack_forget()

    playlist_label.pack(pady=(20, 5))
    playlist_combo.pack()
    name_playlist_label.pack(pady=(20, 5))
    name_playlist.pack()
    new_playlist_label.pack(pady=(20, 5))
    new_playlist_options.pack()
    proceed_button.config(text="Pokračovat", command=lambda: show_options(
        progress_bar=progress_bar,
        playlist_label=playlist_label,
        playlist_combo=playlist_combo,
        name_playlist_label=name_playlist_label,
        name_playlist=name_playlist,
        proceed_button=proceed_button,
        end_program=end_program
    ))
    
    proceed_button.pack(pady=10)

def show_options(
        progress_bar=None,
        playlist_label=None,
        playlist_combo=None,
        name_playlist_label=None,
        name_playlist=None,
        proceed_button=None,
        end_program=None
        ):
    
    if not playlist_combo.get():
        status_label.config(text="První vyber playlist.")
        return
    
    elif not new_playlist_options.get():
        status_label.config(text="První vyber typ playlistu.")
        return
    
    else:
        new_playlist_label.pack_forget()
        new_playlist_options.pack_forget()

        if new_playlist_options.get() == "Specified Genre Playlist":
            genre_combo = ttk.Combobox(
                frame,
                style="My.TCombobox",
                values=allowed_genres_shortened,
                state="readonly",
                width=50
            )
            genre_combo.pack(pady=10)

            create_genre_playlist_button = ttk.Button(
                frame,
                style="My.TButton",
                text="Vytvořit playlist s vybraným žánrem",
                command=lambda: create_genre_playlist(
                    genre_entry=genre_combo,
                    allowed_genres=allowed_genres_shortened,
                    load_button=load_button,
                    playlist_label=playlist_label,
                    playlist_combo=playlist_combo,
                    name_playlist_label=name_playlist_label,
                    name_playlist=name_playlist,
                    create_genre_playlist_button=create_genre_playlist_button,
                    proceed_button=proceed_button,
                    progress_bar=progress_bar,
                    end_program=end_program
                )
            )
            create_genre_playlist_button.pack(pady=10)

            proceed_button.config(text="Zpět", command=lambda: reset_options(genre_combo=genre_combo,
                                                                             create_genre_playlist_button=create_genre_playlist_button,
                                                                             end_program=end_program)
                                                                             )

        elif new_playlist_options.get() == "Smart Shuffle":
            shuffle_option_artist = ttk.Checkbutton(
                frame,
                style="My.TCheckbutton",
                text="Zamíchat interprety"
            )
            shuffle_option_artist.pack(pady=5)

            shuffle_option_language = ttk.Checkbutton(
                frame,
                style="My.TCheckbutton",
                text="Zamíchat jazyky"
            )
            shuffle_option_language.pack(pady=5)

            shuffle_option_genre = ttk.Checkbutton(
                frame,
                style="My.TCheckbutton",
                text="Zamíchat žánry"
            )
            shuffle_option_genre.pack(pady=5)

            shuffle_button = ttk.Button(
                frame,
                style="My.TButton",
                text="Start Shuffle",
                command=lambda: start_shuffle(
                    shuffle_option_artist=shuffle_option_artist,
                    shuffle_option_language=shuffle_option_language,
                    shuffle_option_genre=shuffle_option_genre,
                    load_button=load_button,
                    playlist_label=playlist_label,
                    playlist_combo=playlist_combo,
                    name_playlist_label=name_playlist_label,
                    name_playlist=name_playlist,
                    proceed_button=proceed_button,
                    shuffle_button=shuffle_button,
                    progress_bar=progress_bar,
                    end_program=end_program
                )
            )
            shuffle_button.pack()

            proceed_button.config(text="Zpět", command=lambda: reset_options(shuffle_option_artist=shuffle_option_artist,
                                                                             shuffle_option_language=shuffle_option_language,
                                                                             shuffle_option_genre=shuffle_option_genre,
                                                                             shuffle_button=shuffle_button,
                                                                             end_program=end_program)
                                                                             )
        
root = tk.Tk()

root.title("Spotify Playlist Manager")
root.geometry("0x0")
root.attributes('-fullscreen', True)
root.bind("<Escape>", lambda e: root.attributes('-fullscreen', False))
root.bind("<F11>", lambda e: root.attributes('-fullscreen', True))

style = ttk.Style()
style.theme_use("clam")
style.configure("My.TFrame", background="#101010")
style.configure("My.TLabel", background="#101010", foreground="#1DB954", font=("Arial", 12, "bold"))
style.configure("My.TButton", background="#1DB954", foreground="#101010", font=("Arial", 16, "bold"), padding=10)
style.configure("My.TCombobox", background="#1DB954", foreground="#101010", font=("Arial", 12), padding=5)
style.configure("My.TCheckbutton", background="#101010", foreground="#1DB954", font=("Arial", 12, "bold"))
style.configure("My.TEntry", background="#1DB954", foreground="#101010", font=("Arial", 12), padding=5)
style.configure("My.Horizontal.TProgressbar", troughcolor="#101010", background="#1DB954", thickness=20)

frame = ttk.Frame(root, style="My.TFrame", padding=20)
frame.pack(fill="both", expand=True)

title = ttk.Label(
    frame,
    style="My.TLabel",
    text="Spotify Playlist Manager",
    font=("Arial", 50, "bold")
)
title.pack(pady=20)

status_label = ttk.Label(
    frame,
    style="My.TLabel",
    text="Připraveno"
)
status_label.pack(pady=20)

load_button = ttk.Button(
    frame,
    style="My.TButton",
    text="Načíst playlisty",
    command=load_playlists
)
load_button.pack(pady=10)

playlist_label = ttk.Label(
    frame,
    style="My.TLabel",
    text="Vyber playlist:"
)
playlist_label.pack(pady=(20, 5))

playlist_combo = ttk.Combobox(
    frame,
    style="My.TCombobox",
    state="readonly",
    width=50
)
playlist_combo.pack()

name_playlist_label = ttk.Label(
    frame,
    style="My.TLabel",
    text="Zadej název nového playlistu:"
)
name_playlist_label.pack(pady=(20, 5))

name_playlist = ttk.Entry(
    frame,
    style="My.TEntry",
    width=50
)
name_playlist.pack()

new_playlist_label = ttk.Label(
    frame,
    style="My.TLabel",
    text="Vyber typ nového playlistu:"
)
new_playlist_label.pack(pady=(20, 5))

new_playlist_options = ttk.Combobox(
    frame,
    style="My.TCombobox",
    values=["Smart Shuffle", "Specified Genre Playlist"],
    state="readonly",
    width=50
)
new_playlist_options.pack()

root.update()
    
progress_bar = ttk.Progressbar(
    frame,
    style="My.Horizontal.TProgressbar",
    orient="horizontal",
    length=500,
    mode="determinate"
)
progress_bar.pack(pady=10, side="bottom")
progress_bar.pack_forget()

proceed_button = ttk.Button(
    frame,
    style="My.TButton",
    text="Pokračovat",
    command=lambda: show_options(progress_bar=progress_bar,
                                 playlist_label=playlist_label,
                                 playlist_combo=playlist_combo,
                                 name_playlist_label=name_playlist_label,
                                 name_playlist=name_playlist,
                                 proceed_button=proceed_button,
                                 end_program=end_program
                                )
)
proceed_button.pack(pady=10)

end_program = ttk.Button(
    frame,
    style="My.TButton",
    text="Ukončit program",
    command=root.destroy
)
end_program.pack(pady=10, side="bottom")

root.mainloop()