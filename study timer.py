from tkinter import *
from datetime import datetime
from tkinter import ttk
from tkinter import messagebox
from webbrowser import BackgroundBrowser
import pygame
import os

# window
window = Tk()
window.title('Study Timer')
window.minsize(375, 700)
window.geometry('360x640')
window.config(bg='#F5F5DC')

#----------FUNCTIONS----------

FREQUENT_TIMER_FILE = "frequent_timers.txt"

# Load frequent timers from file and display them in the listbox
def load_frequent_timers():
    frequent_timer_listbox.delete(0, END)
    try:
        with open(FREQUENT_TIMER_FILE, "r") as file:
            timers = file.readlines()
            for timer in timers:
                timer = timer.strip()
                if timer:
                    frequent_timer_listbox.insert(END, timer)
    except FileNotFoundError:
        open(FREQUENT_TIMER_FILE, "w").close()

def save_frequent_timer(hours, minutes, seconds, task_name):
    """Save countdown timers with task names and keep only the 5 most recent timers."""
    timer_entry = f"[{hours:02}:{minutes:02}:{seconds:02}] {task_name}"
    timers = []

    try:
        with open(FREQUENT_TIMER_FILE, "r") as file:
            timers = file.readlines()
            timers = [timer.strip() for timer in timers if timer.strip()]
    except FileNotFoundError:
        pass

    # Prevent duplicates
    if timer_entry in timers:
        timers.remove(timer_entry)
    timers.append(timer_entry)

    # Keep only the 5 most recent timers
    timers = timers[-10:]

    with open(FREQUENT_TIMER_FILE, "w") as file:
        for timer in timers:
            file.write(timer + "\n")

    load_frequent_timers()

confirm_task = False
        
# Populate the input fields with the selected timer's time and task name.
def apply_selected_timer(event):
    global confirm_task

    # Stop the count-up timer if it's running
    if running:
        end_countup_timer()

    selected_timer = frequent_timer_listbox.get(ACTIVE)
    try:
        if selected_timer:
            # Extract time and task name
            time_part = selected_timer.split(']')[0][1:]
            task_name = selected_timer.split('] ')[1]
            
            hours, minutes, seconds = map(int, time_part.split(":"))

            hours_input.config(state='normal')
            minutes_input.config(state='normal')
            seconds_input.config(state='normal')

            hours_input.delete(0, END)
            hours_input.insert(0, f"{hours:02}")
            
            minutes_input.delete(0, END)
            minutes_input.insert(0, f"{minutes:02}")

            seconds_input.delete(0, END)
            seconds_input.insert(0, f"{seconds:02}")
            
            task_input.config(state='normal')
            task_input.delete(0, END)
            task_input.insert(0, task_name)
            task_input.config(state='disable', disabledbackground='#F5F5DC', disabledforeground='black')
            hours_input.config(state='disable', disabledbackground='#F5F5DC', disabledforeground='black', relief = 'flat')
            minutes_input.config(state='disable', disabledbackground='#F5F5DC', disabledforeground='black', relief = 'flat')
            seconds_input.config(state='disable', disabledbackground='#F5F5DC', disabledforeground='black', relief = 'flat')
            
            confirm_task = True  

            x.set(1) 
            mode_button.config(text="Count Down")

            # display the undo button so that the user coulc reset the timer to default after selecting the frequent timer 
            undo_button.pack(in_ = middle_6th_frame, side = 'top', anchor = 'center', pady = 2)

    except Exception as e:
        messagebox.showerror("Error", f"Invalid timer format: {selected_timer}\nError: {str(e)}")


def update_time():
    current_time = datetime.now().strftime("%H:%M:%S")
    time_label.config(text=f'TIME: {current_time}')  
    time_label.after(1000, update_time)  


# Undo setting
def undo_setting():
    undo = messagebox.askyesno('ALERT','Do you want to set the timer input and task input back to default?')
    if undo:
        hours_input.config(state = 'normal', background = '#F5F5DC', foreground ='black')
        hours_input.delete(0, 'end')
        hours_input.insert(0, '00')
        hours_input.config(relief = 'groove')

        minutes_input.config(state = 'normal', background = '#F5F5DC', foreground ='black')
        minutes_input.delete(0, 'end')
        minutes_input.insert(0, '00')
        minutes_input.config(relief = 'groove')

        seconds_input.config(state = 'normal', background = '#F5F5DC', foreground ='black')
        seconds_input.delete(0, 'end')
        seconds_input.insert(0, '00')
        seconds_input.config(relief = 'groove')
        
        undo_button.pack_forget()
        task_input.config(state='normal', background = '#F5F5DC', foreground ='black')
        task_input.delete(0, 'end')
        task_input.insert(0, ' Enter Task Name')
        task_input.config(font=('Helvetica', 10), fg = 'gray')
        undo_button.pack_forget()

        x.set(-1) 
        mode_button.config(text="Mode")
        
    else:
        return

x = IntVar(value = -1)

def select_mode_window():
    mode_window = Toplevel(window)
    mode_window.title("Select Mode")
    mode_window.geometry("300x300")
    mode_window.config(bg="#F5F5DC")
    
    Label(window, text='').pack()
    Label(mode_window, text=" Select a Mode ", font=("Helvetica", 15), bg="#F5F5DC").pack()
    Label(mode_window, text="", bg="#F5F5DC").pack()

    mode = ['Count Up', 'Count Down']
    mode_explanation = (('[00:00 → ∞] Start counting from 00:00 until manually stopped by user.'),
                        ('[01:00 → 00:00] Count down from 01:00 until the time is up.'))

    for index in range(len(mode)):
        Radiobutton(mode_window, value=index, variable=x, text=mode[index], padx=5, pady=1, bg='#F5F5DC', font=("Helvetica", 12), relief=FLAT, width=30, activebackground='#F5F5DC').pack(anchor='w', padx=10)
        Label(mode_window, text=mode_explanation[index], relief=SOLID, wraplength=270, bg='#F5F5DC', font=("Helvetica", 10), anchor='w', pady=5, padx=5).pack(anchor='center', padx=10, pady=10)

    def save_mode():
        selected_mode = mode[x.get()]
        mode_button.config(text= f'{selected_mode}')

        mode_chosen = x.get()

        if mode_chosen == 0:  

            hours_input.config(state = 'normal', background = '#F5F5DC', foreground ='black')
            hours_input.delete(0, 'end')
            hours_input.insert(0, '00')

            minutes_input.config(state = 'normal', background = '#F5F5DC', foreground ='black')
            minutes_input.delete(0, 'end')
            minutes_input.insert(0, '00')

            seconds_input.config(state = 'normal', background = '#F5F5DC', foreground ='black')
            seconds_input.delete(0, 'end')
            seconds_input.insert(0, '00')

            hours_input.config(state='disable', relief='flat', disabledbackground='#F5F5DC', disabledforeground='black')
            minutes_input.config(state='disable', relief='flat', disabledbackground='#F5F5DC', disabledforeground='black')
            seconds_input.config(state='disable', relief='flat', disabledbackground='#F5F5DC', disabledforeground='black')

        elif mode_chosen == 1:  
            hours_input.config(state='normal', relief='groove')
            minutes_input.config(state='normal', relief='groove')
            seconds_input.config(state='normal', relief='groove')
        
        undo_button.pack_forget()
        if task_input['state'] == 'disabled':
            task_input.config(state='normal', background = '#F5F5DC', foreground ='black')
            task_input.delete(0, 'end')
            task_input.insert(0, ' Enter Task Name')
            task_input.config(font=('Helvetica', 10), fg = 'gray')

        mode_window.destroy() 

    Label(mode_window, text="", bg="#F5F5DC").pack()
    Button(mode_window, text='SAVE', padx=5, pady=1, bg='#D2B48C', font=("Helvetica", 12), relief=FLAT, width=15, activebackground='#D2B48C', command=save_mode).pack()

is_auto_task = False   
            
def clear_placeholder(event):
    if event.widget.get() in ['00', '']:
        event.widget.delete(0, 'end')

def clear_placeholder_task(event):
    if event.widget.get() == ' Enter Task Name':
        event.widget.delete(0, 'end') 
        event.widget.config(fg='black') 

alarm = ['Alarm 1', 'Alarm 2', 'Alarm 3', 'Alarm 4', 'Alarm 5']
alarm_sounds = {
    "Alarm 1": "alarm1.mp3",
    "Alarm 2": "alarm2.mp3",
    "Alarm 3": "alarm3.mp3",
    "Alarm 4": "alarm4.mp3",
    "Alarm 5": "alarm5.mp3",
}

y = IntVar(value=-1) 

def choose_alarm():
    global y, alarm_sounds, alarm, stop_timer

    alarm_window = Toplevel(window)
    alarm_window.title("Select Alarm")
    alarm_window.geometry("300x300")
    alarm_window.config(bg="#F5F5DC")

    Label(alarm_window, text=" Select an Alarm: ", font=("Helvetica", 15), bg="#F5F5DC").pack(pady=10)

    def play_alarm():
        """Play the selected alarm in a loop."""
        pygame.mixer.init()
        pygame.mixer.music.stop()
        if y.get() != -1:
            pygame.mixer.music.load(alarm_sounds[alarm[y.get()]])
            pygame.mixer.music.play(loops=-1)  # Play indefinitely

    for index in range(len(alarm)):
        Radiobutton(alarm_window, value=index, variable=y,
            text=alarm[index], padx=5, pady=1, bg="#F5F5DC", font=("Helvetica", 12), relief=FLAT, activebackground="#F5F5DC", command=play_alarm ).pack(anchor="w", padx=10)

    def save_mode():
        """Stop the alarm and save the selected mode."""
        if y.get() != -1:  # Ensure a selection has been made
            selected_alarm = alarm[y.get()]
            alarm_button.config(text=f"{selected_alarm}")
        pygame.mixer.music.stop()
        alarm_window.destroy()

    def stop_alarm_and_timer():
        """Stop the alarm sound and the timer when the window is closed."""
        pygame.mixer.music.stop()
        stop_timer = True  # This assumes a global stop_timer is used for the timer
        alarm_window.destroy()

    # Bind the close button (X) to stop the alarm and close the window
    alarm_window.protocol("WM_DELETE_WINDOW", stop_alarm_and_timer)

    Button(alarm_window,text="SAVE",padx=5,pady=1,bg="#D2B48C",font=("Helvetica", 12), relief=FLAT,width=15,activebackground="#D2B48C",command=save_mode,).pack(pady=20)

remaining_time = 0  

'''
countdown timer - calculate time -> start count dwon timer -> reset/ stop timer -> stop_countdown_timer 
'''

#countdown - calculate the timer before start 
def calculate_time():
    try:
        global stop_timer, stop_button, reset_button, total_time, is_continue, main_timer_frame, hours_input, minutes_input, seconds_input
        
        invalid = False

        hours = int(hours_input.get())
        minutes = int(minutes_input.get())
        seconds = int(seconds_input.get())

        if hours < 0 or hours > 99:
            messagebox.showerror('ERROR', 'Hours must be between 0 and 99.')
            window.focus_set()
            hours_input.delete(0, 'end')
            hours_input.insert(0, '00')
            invalid = True
        if minutes < 0 or minutes >= 60:
            messagebox.showerror('ERROR', 'Minutes must be between 0 and 59.')
            window.focus_set()
            minutes_input.delete(0, 'end')
            minutes_input.insert(0, '00')
            invalid = True
        if seconds < 0 or seconds >= 60:
            messagebox.showerror('ERROR', 'Seconds must be between 0 and 59.')
            window.focus_set()
            seconds_input.delete(0, 'end')
            seconds_input.insert(0, '00')
            invalid = True
            
        if invalid:
           return

        total_time = (hours * 3600) + (minutes * 60) + seconds

        if total_time <= 0:
            messagebox.showerror('ERROR', 'Time must be greater than zero.')
            return

        stop_timer = False 

    except ValueError:
        messagebox.showerror("ERROR", "Invalid input. Please enter integers for hours, minutes, and seconds.")
        hours_input.config(state='normal')
        minutes_input.config(state='normal')
        seconds_input.config(state='normal')

        hours_input.delete(0, 'end')
        minutes_input.delete(0, 'end')
        seconds_input.delete(0, 'end')

        hours_input.insert(0, '00')
        minutes_input.insert(0, '00')
        seconds_input.insert(0, '00')

        hours_input.config(relief='groove')
        minutes_input.config(relief='groove')
        seconds_input.config(relief='groove')
        return

    else:
        if not is_continue:  
            day_date.pack_forget()
            middle_4th_2_frame.pack_forget()
            middle_5th_2_frame.pack_forget()
            undo_button.pack_forget()
            task_input.config(state = 'disable', disabledbackground= '#F5F5DC', disabledforeground= 'black')
            
            # ----- FRAME -----
            main_timer_frame = Frame(window, bg='#F5F5DC')
            main_timer_frame.pack(in_=middle_4th_frame, fill='both', expand=True)
            
            stop_button = Button(main_timer_frame, text='Stop', font=('Helvetica', 10), padx=3, pady=3, width=15, height=1, activebackground='#D2B48C', relief=FLAT, bg='#D2B48C', command=stop_countdown_timer)
            reset_button = Button(main_timer_frame, text='Reset', font=('Helvetica', 10), padx=3, pady=3, width=15, height=1, activebackground='#D2B48C', relief=FLAT, bg='#D2B48C', command = reset_inputs)

            # Display
            stop_button.pack(in_=main_timer_frame, side='left', anchor='n', expand=True, pady=20)
            reset_button.pack(in_=main_timer_frame, side='left', anchor='n', expand=True, pady=20)

            hours_input.config(state='disabled')
            minutes_input.config(state='disabled')
            seconds_input.config(state='disabled')

        start_countdown(total_time)

# countdown - start  
def start_countdown(total_time, original_time=None):
    global stop_timer, remaining_time
    
    if original_time is None:
        original_time = total_time

    if stop_timer:
        remaining_time = total_time
        return

    if total_time >= 0:
        hours = total_time // 3600
        minutes = (total_time % 3600) // 60
        seconds = total_time % 60

        # Update timer display
        hours_input.config(state='normal')
        hours_input.delete(0, 'end')
        hours_input.insert(0, f"{hours:02}")
        hours_input.config(state='disabled', disabledbackground='#F5F5DC', disabledforeground='black', relief='flat')

        minutes_input.config(state='normal')
        minutes_input.delete(0, 'end')
        minutes_input.insert(0, f"{minutes:02}")
        minutes_input.config(state='disabled', disabledbackground='#F5F5DC', disabledforeground='black', relief='flat')

        seconds_input.config(state='normal')
        seconds_input.delete(0, 'end')
        seconds_input.insert(0, f"{seconds:02}")
        seconds_input.config(state='disabled', disabledbackground='#F5F5DC', disabledforeground='black', relief='flat')

        remaining_time = total_time - 1
        window.after(1000, start_countdown, remaining_time, original_time)
    else:
        pygame.mixer.init()
        pygame.mixer.music.load(alarm_sounds[alarm[y.get()]])
        pygame.mixer.music.play(loops=-1)

        def show_focus_duration():
            hours = original_time // 3600
            minutes = (original_time % 3600) // 60
            seconds = original_time % 60
            focus_msg = f"You focused for {hours:02}:{minutes:02}:{seconds:02}"
            messagebox.showinfo("Focus Duration", focus_msg)

        def messagebox_close():
            pygame.mixer.music.stop()
            save_frequent_timer(
                original_time // 3600,
                (original_time % 3600) // 60,
                original_time % 60,
                task_input.get() if task_input.get() else "Unnamed Task"
            )
            reset_inputs()

        messagebox.showinfo("Timer", "Time's up!")
        messagebox_close()
        task_input.config(state='normal')
        task_input.delete(0, 'end')
        task_input.insert(0, ' Enter Task Name')
        task_input.config(font=('Helvetica', 10), fg = 'gray')
        show_focus_duration()

#countdown - stop:
def stop_countdown_timer():
    global stop_timer, stop_button, remaining_time

    if stop_button.cget('text') == 'Stop':
        stop_button.config(text='Continue')
        stop_timer = True  
    else:
        stop_button.config(text='Stop')
        stop_timer = False  
        start_countdown(remaining_time)  

def reset_inputs():
    global stop_timer, stop_button, reset_button, main_timer_frame, alarm, total_time

    task_input.config(state = 'normal')

    stop_timer = True 
    total_time = 0  

    hours_input.config(state='normal')
    minutes_input.config(state='normal')
    seconds_input.config(state='normal')

    hours_input.delete(0, 'end')
    minutes_input.delete(0, 'end')
    seconds_input.delete(0, 'end')

    hours_input.insert(0, '00')
    minutes_input.insert(0, '00')
    seconds_input.insert(0, '00')

    task_input.config(state='normal')
    task_input.delete(0, 'end')
    task_input.insert(0, ' Enter Task Name')
    task_input.config(font=('Helvetica', 10), fg = 'gray')

    hours_input.config(relief='groove')
    minutes_input.config(relief='groove')
    seconds_input.config(relief='groove')

    x.set(-1) 
    mode_button.config(text="Mode")


    main_timer_frame.pack_forget()
    day_date.pack(in_=top_frame, anchor='center', padx=10, pady=10, fill='x')
    middle_4th_2_frame.pack(in_=middle_4th_frame, fill='both')
    middle_5th_2_frame.pack(in_=middle_5th_frame, fill='both')

    window.focus_set()


'''
count up timer - display_countup_timer -> update_countup_timer -> stop_countup_timer -> end_countup_timer
'''

def display_countup_timer():
    global pause_button, main_timer_frame2, running, paused, hours2, minutes2, seconds2

    task_input.config(state = 'disable', disabledbackground= '#F5F5DC', disabledforeground= 'black')
    
    # Reset timer variables
    running = True
    paused = False
    hours2 = 0
    minutes2 = 0
    seconds2 = 0

    # Hide other elements
    day_date.pack_forget()
    middle_4th_2_frame.pack_forget()
    middle_5th_2_frame.pack_forget()
            
    # ----- FRAME -----
    main_timer_frame2 = Frame(window, bg='#F5F5DC')
    main_timer_frame2.pack(in_=middle_4th_frame, fill='both', expand=True)
            
    pause_button = Button(main_timer_frame2, text='Pause', font=('Helvetica', 10), padx=3, pady=3, width=15, height=1, activebackground='#D2B48C', relief=FLAT, bg='#D2B48C', command=stop_countup_timer)
    end_button = Button(main_timer_frame2, text='End', font=('Helvetica', 10), padx=3, pady=3, width=15, height=1, activebackground='#D2B48C', relief=FLAT, bg='#D2B48C', command = end_countup_timer)

    # Display
    pause_button.pack(in_=main_timer_frame2, side='left', anchor='n', expand=True, pady=20)
    end_button.pack(in_=main_timer_frame2, side='left', anchor='n', expand=True, pady=20)

    hours_input.config(state='disabled')
    minutes_input.config(state='disabled')
    seconds_input.config(state='disabled')

    update_countup_timer()

running = False
paused = False
hours2 = 0
minutes2 = 0
seconds2 = 0

def update_countup_timer():
    global hours2, minutes2, seconds2, running, paused
    
    if not running or paused:
        return

    seconds2 += 1
    if seconds2 == 60:
        seconds2 = 0
        minutes2 += 1
    if minutes2 == 60:
        minutes2 = 0
        hours2 += 1
    
    # Update input fields
    hours_input.config(state='normal')
    hours_input.delete(0, 'end')
    hours_input.insert(0, f'{hours2:02}')
    hours_input.config(state='disabled', disabledbackground='#F5F5DC', disabledforeground='black', relief='flat')

    minutes_input.config(state='normal')
    minutes_input.delete(0, 'end')
    minutes_input.insert(0, f'{minutes2:02}')
    minutes_input.config(state='disabled', disabledbackground='#F5F5DC', disabledforeground='black', relief='flat')
    
    seconds_input.config(state='normal')
    seconds_input.delete(0, 'end')
    seconds_input.insert(0, f'{seconds2:02}')
    seconds_input.config(state='disabled', disabledbackground='#F5F5DC', disabledforeground='black', relief='flat')
    
    # Correctly schedule the next update only if running
    if running and not paused:
        window.after(1000, update_countup_timer)

def stop_countup_timer():
    global running, paused
    
    if not running:
        return

    if pause_button.cget('text') == 'Pause':
        pause_button.config(text='Continue')
        paused = True
    else:
        pause_button.config(text='Pause')
        paused = False
        update_countup_timer()

def end_countup_timer():
    global running, paused, hours_input, minutes_input, seconds_input, main_timer_frame2
    running = False
    paused = False
    
    hours_input.config(state='normal')
    minutes_input.config(state='normal')
    seconds_input.config(state='normal')

    hours_input.delete(0, 'end')
    minutes_input.delete(0, 'end')
    seconds_input.delete(0, 'end')

    hours_input.insert(0, '00')
    minutes_input.insert(0, '00')
    seconds_input.insert(0, '00')

    hours_input.config(state='disable')
    minutes_input.config(state='disable')
    seconds_input.config(state='disable')

    main_timer_frame2.pack_forget()
    day_date.pack(in_=top_frame, anchor='center', padx=10, pady=10, fill = 'x')
    middle_4th_2_frame.pack(in_ = middle_4th_frame,  fill = 'both')
    middle_5th_2_frame.pack(in_ = middle_5th_frame,  fill = 'both')
    task_input.config(state= 'normal', bg = '#F5F5DC', fg = 'gray')
    task_input.delete(0, 'end')
    task_input.insert(0, ' Enter Task Name')
    task_input.config(font=('Helvetica', 10), fg = 'gray')


    def show_countup_focus():
        focus_msg = f"You focused for {hours2:02}:{minutes2:02}:{seconds2:02}"
        messagebox.showinfo("Focus Duration", focus_msg)

    show_countup_focus()

    window.focus_set()

stop_timer = False
is_continue = False

def timer():
    global confirm_task
    #WHILE LOOP
    while True:
        # Skip validation if task is confirmed (e.g., from a frequent timer)
        if confirm_task:
            break

        # Check task name length
        task_name = task_input.get()
        if len(task_name) > 20:
            messagebox.showerror('ALERT', 'Maximum character for task name is 20 including whitespace!!!')
            task_input.delete(0, END)
            return

        # Ensure a mode is selected
        if x is None or x.get() == -1:
            messagebox.showerror('ALERT', 'Mode must be selected before starting the timer!!!')
            return

        # Ensure task name is entered
        if len(task_name) == 0 or task_name == ' Enter Task Name':
            messagebox.showerror('ERROR', 'Please type something for task name :)')
            return

        else:
            confirm_task = True
            break


    if x.get() == 0:  # Count Up mode
        display_countup_timer()
    elif x.get() == 1:  # Count Down mode
        calculate_time()

    # Reset confirm_task for next run
    confirm_task = False

#----------DEFINE & SETTINGS----------

# top frame
top_frame = Frame(window, bg='#F5F5DC')

#middle_1st_frame
middle_1st_frame = Frame(window, bg='#F5F5DC')

# Task container  
task_container = Frame(middle_1st_frame, bg='#F5F5DC', )

#middle 2nd frame 
middle_2nd_frame = Frame(window, bg='#F5F5DC', height = 250)

#middle 3rd frame 
middle_3rd_frame = Frame(window, bg = '#F5F5DC')

#midle 4th frame 
middle_4th_frame = Frame(window, bg='#F5F5DC')

# middle_4th_2_frame
middle_4th_2_frame = Frame(middle_4th_frame, bg='#F5F5DC')

# middle 5th frame 
middle_5th_frame = Frame (window, bg = '#F5F5DC')

# middle 5th 2 frame
middle_5th_2_frame = Frame(middle_5th_frame, bg='#F5F5DC')

# middel 6th frame 
middle_6th_frame = Frame (window, bg = '#F5F5DC')

# mode button
mode_button = Button(window, text='Mode', font=('Helvetica', 10), padx=3, pady=3, width=10, height=1, activebackground='#D2B48C', relief = FLAT, bg='#D2B48C', command = select_mode_window)

# clock_button
start_button = Button(window, text='START', font=('Helvetica', 10), padx=3, pady=3, width=10, height=1, activebackground='#D2B48C', relief = FLAT, bg='#D2B48C', command = timer)

# alarm button
alarm_button = Button(window, text='Alarm', font=('Helvetica', 10), padx=3, pady=3, width=10, height=1, activebackground='#D2B48C', relief = FLAT, bg='#D2B48C', command = choose_alarm)

# fullscreen button
#fs_button = Button(window, text='Fullscreen', font=('Helvetica', 10), padx=3, pady=3, width=10, height=1, activebackground='#D2B48C', relief = FLAT, bg='#D2B48C')

# Date and day
current_datetime = datetime.now()
current_day = current_datetime.strftime("%A")  
current_date = current_datetime.strftime("%Y-%m-%d") 
day_date = Label(top_frame, text=f'{current_day}, {current_date}', font=('Helvetica', 10), bg='#F5F5DC', relief='solid', padx = 0, pady = 0, justify = CENTER, width = 30, height =2 )

#Current time 
time_label = Label(window, font=('Helvetica', 15), padx=20, pady=3, bg='#F5F5DC', text=" ", relief = FLAT)

# Task name 
task_label = Label(window, font=('Helvetica', 10), bg='#F5F5DC', relief=FLAT, text="Task:")

# Task input
global task_input
task_input = Entry(window, font=('Helvetica', 10), justify='center', bg='#F5F5DC', relief=SOLID, fg ='gray')
task_input.insert(0, ' Enter Task Name')
task_input.bind('<FocusIn>', clear_placeholder_task )

# Frequent Timer
frequent_timer_label = Label(middle_5th_2_frame, text="Frequent Timers", font=("Helvetica", 12, "bold"), bg="#F5F5DC", fg="Black", relief='flat', padx=5, pady=5)
frequent_timer_label.pack(side='top', anchor='center', pady=5)
frequent_timer_frame = Frame(middle_5th_2_frame, bg="#F5F5DC")
frequent_timer_frame.pack(side='top', anchor='center', padx=5, pady=5)
frequent_timer_listbox = Listbox(frequent_timer_frame, width=40, height=8, bg="#F5F5DC", selectforeground="black", selectbackground = '#F5F5DC', relief='groove', bd=2, highlightthickness=0)
scrollbar = Scrollbar(frequent_timer_frame, orient=VERTICAL,width=14, command=frequent_timer_listbox.yview)
frequent_timer_listbox.config(yscrollcommand=scrollbar.set)
frequent_timer_listbox.pack(side=LEFT, fill=BOTH, expand=True)
scrollbar.pack(side=RIGHT, fill=Y)
frequent_timer_listbox.bind("<Double-Button-1>", apply_selected_timer)

#round  
round_image = PhotoImage (file=os.path.abspath("round.png"))
round_label = Label(middle_2nd_frame, image = round_image, width = 250, height = 250, bg = '#F5F5DC', font=("Helvetica", 10))
round_label.image = round_image

#timer_setting 
timer_frame = Frame(round_label, bg = '#F5F5DC')

hours_input = Entry(timer_frame, font=("Helvetica", 20), bg="#F5F5DC", width=2)
hours_input.insert(0, '00')
hours_label = Label(timer_frame, text='hours', font=("Helvetica", 10), bg="#F5F5DC")
hours_input.bind('<FocusIn>', clear_placeholder)
seperator1_label = Label(timer_frame, text = ':', font=("Helvetica", 20), bg="#F5F5DC" )

minutes_input = Entry(timer_frame, font=("Helvetica", 20), bg="#F5F5DC", width=2)
minutes_input.insert(0, '00')
minuetes_label = Label(timer_frame, text='mins', font=("Helvetica", 10), bg="#F5F5DC")
minutes_input.bind('<FocusIn>', clear_placeholder)
seperator2_label = Label(timer_frame, text = ':', font=("Helvetica", 20), bg="#F5F5DC" )

seconds_input = Entry(timer_frame, font=("Helvetica", 20), bg="#F5F5DC", width=2)
seconds_input.insert(0, '00')
seconds_input.bind('<FocusIn>', clear_placeholder)
seconds_label = Label(timer_frame, text='sec', font=("Helvetica", 10), bg="#F5F5DC")

# undo button after clicking the frequent timer to make the timer inout and task input reset to default 
undo_button = Button (window, text='UNDO', font=('Helvetica', 10), padx=3, pady=3, width=10, height=1, activebackground='#D2B48C', relief = FLAT, bg='#D2B48C',command = undo_setting)

#----------DISPLAY----------

# Frame  

top_frame.pack(side='top', pady=5)

middle_1st_frame.pack(side = 'top', fill = 'x')
middle_2nd_frame.pack(side = 'top', fill = 'both')
middle_3rd_frame.pack(side='top', fill='both')
middle_4th_frame.pack(side='top', fill='both', expand=True)
middle_4th_2_frame.pack(in_ = middle_4th_frame,  fill = 'both')
middle_5th_frame.pack(side='top', fill='both', expand=True)
middle_5th_2_frame.pack(in_ = middle_5th_frame,  fill = 'both')
middle_6th_frame.pack(side='top', fill='both', expand=True)

# Top left frame
day_date.pack(in_=top_frame, anchor='center', padx=10, pady=10)

# Middle 1st frame 
task_container.pack(expand=True)
task_label.pack(in_=task_container, side='left', padx=5)
task_input.pack(in_=task_container, side='left', padx=5)

# Middle 2nd frame
round_label.pack(in_ = middle_2nd_frame, anchor = 'center', expand = 'True', padx = 0, pady =5)
timer_frame.grid(row=0, column=0, columnspan=1, pady=95, padx = 50)

hours_input.grid(row=0, column=1, padx=3)
seperator1_label.grid(row=0, column=2, padx=3)
minutes_input.grid(row=0, column=3, padx=3)
seperator2_label.grid(row=0, column=4, padx=3)
seconds_input.grid(row=0, column=5, padx=3)

hours_label.grid(row=1, column=1, padx=3)
minuetes_label.grid(row=1, column=3, padx=3)
seconds_label.grid(row=1, column=5, padx=3)

# Middle 3rd frame 
time_label.pack(in_ = middle_3rd_frame, side = 'top', pady = 5)
update_time()

# Middle 4th frame
mode_button.pack(in_= middle_4th_2_frame, side = 'left' , anchor = 'n', pady=20, expand = True)
start_button.pack(in_= middle_4th_2_frame, side = 'left', anchor = 'n', pady=20, expand = True)
alarm_button.pack(in_= middle_4th_2_frame, side = 'left', anchor = 'n', pady=20, expand = True)

# others
load_frequent_timers()
window.mainloop()
