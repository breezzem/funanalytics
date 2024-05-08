import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import pandas as pd
import sqlite3
import hashlib
import os
import warnings
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn_extra.cluster import KMedoids
from sklearn.metrics import silhouette_score, davies_bouldin_score
from datetime import datetime
from tkinter.filedialog import asksaveasfilename

warnings.filterwarnings("ignore")

def initialize_db():
  conn = sqlite3.connect('users.db')
  c = conn.cursor()
  c.execute('''CREATE TABLE IF NOT EXISTS users (
                 id INTEGER PRIMARY KEY,
                 username TEXT NOT NULL UNIQUE,
                 password TEXT NOT NULL)''')
  conn.commit()
  conn.close()

def register_user(username, password):
  conn = sqlite3.connect('users.db')
  c = conn.cursor()
  try:
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    c.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_password))
    conn.commit()
    messagebox.showinfo("Success", "Registration successful")
  except sqlite3.IntegrityError:
    messagebox.showerror("Error", "Username already exists")
  conn.close()

def login_user(username, password):
  conn = sqlite3.connect('users.db')
  c = conn.cursor()
  c.execute('SELECT password FROM users WHERE username = ?', (username,))
  result = c.fetchone()
  conn.close()

  if result:
    stored_password = result[0]
    if stored_password == hashlib.sha256(password.encode()).hexdigest():
      messagebox.showinfo("Success", "Login successful")
      show_dashboard(username)
    else:
      messagebox.showerror("Error", "Incorrect password")
  else:
    messagebox.showerror("Error", "Username not found")

def show_register_form():
  clear_window()

  register_frame = tk.Frame(root, bg="#ffffff")
  register_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.4, relheight=0.6)

  tk.Label(register_frame, text="Register", font=("Arial", 24, "bold"), bg="#ffffff", fg="black").pack(pady=20)

  username_label = tk.Label(register_frame, text="Username:", font=("Arial", 14), bg="#ffffff", fg="black")
  username_label.pack()
  username_entry = tk.Entry(register_frame, font=("Arial", 14))
  username_entry.pack(pady=5)

  password_label = tk.Label(register_frame, text="Password:", font=("Arial", 14), bg="#ffffff", fg="black")
  password_label.pack()
  password_entry = tk.Entry(register_frame, show="*", font=("Arial", 14))
  password_entry.pack(pady=5)

  register_button = tk.Button(register_frame, text="Register", font=("Arial", 14), command=lambda: register_user(username_entry.get(), password_entry.get()), bg="#4CAF50", fg="black")
  register_button.pack(pady=20)

  back_button = tk.Button(register_frame, text="Back to Login", font=("Arial", 12), command=show_login_form, bg="#f44336", fg="black")
  back_button.pack(pady=10)

def show_login_form():
  clear_window()

  login_frame = tk.Frame(root, bg="#ffffff")
  login_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.4, relheight=0.5)

  tk.Label(login_frame, text="Login", font=("Arial", 24, "bold"), bg="#ffffff", fg="black").pack(pady=20)

  username_label = tk.Label(login_frame, text="Username:", font=("Arial", 14), bg="#ffffff", fg="black")
  username_label.pack()
  username_entry = tk.Entry(login_frame, font=("Arial", 14))
  username_entry.pack(pady=5)

  password_label = tk.Label(login_frame, text="Password:", font=("Arial", 14), bg="#ffffff", fg="black")
  password_label.pack()
  password_entry = tk.Entry(login_frame, show="*", font=("Arial", 14))
  password_entry.pack(pady=5)

  login_button = tk.Button(login_frame, text="Login", font=("Arial", 14), command=lambda: login_user(username_entry.get(), password_entry.get()), bg="#4CAF50", fg="black")
  login_button.pack(pady=20)

  register_button = tk.Button(login_frame, text="Register", font=("Arial", 12), command=show_register_form, bg="#2196F3", fg="black")
  register_button.pack(pady=10)

def show_dashboard(username):
  clear_window()

  dashboard_frame = tk.Frame(root, bg="#ffffff")
  dashboard_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.4, relheight=0.9)

  tk.Label(dashboard_frame, text=f"Welcome, {username}!", font=("Arial", 24, "bold"), bg="#ffffff", fg="black").pack(pady=20)

  tk.Label(dashboard_frame, text="Select CSV File:", font=("Arial", 14), bg="#ffffff", fg="black").pack(pady=10)
  global csv_var
  csv_var = tk.StringVar(root)
  csv_options = get_csv_files()
  global csv_dropdown
  csv_dropdown = ttk.Combobox(dashboard_frame, textvariable=csv_var, values=csv_options, state="readonly", width=50)
  csv_dropdown.pack(pady=5)
  csv_dropdown.bind("<<ComboboxSelected>>", update_fields_dropdown)

  tk.Label(dashboard_frame, text="Select Field:", font=("Arial", 14), bg="#ffffff", fg="black").pack(pady=10)
  global field_var
  field_var = tk.StringVar(root)
  global field_dropdown
  field_dropdown = ttk.Combobox(dashboard_frame, textvariable=field_var, state="readonly", width=50)
  field_dropdown.pack(pady=5)

  tk.Label(dashboard_frame, text="Select From Date:", font=("Arial", 14), bg="#ffffff", fg="black").pack(pady=10)
  global from_date
  from_date = DateEntry(dashboard_frame, date_pattern='dd/mm/yy', width=47)
  from_date.pack(pady=5)

  tk.Label(dashboard_frame, text="Select To Date:", font=("Arial", 14), bg="#ffffff", fg="black").pack(pady=10)
  global to_date
  to_date = DateEntry(dashboard_frame, date_pattern='dd/mm/yy', width=47)
  to_date.pack(pady=5)

  tk.Label(dashboard_frame, text="Select From Time:", font=("Arial", 14), bg="#ffffff", fg="black").pack(pady=10)
  global from_time
  from_time = ttk.Combobox(dashboard_frame, values=[f'{i:02d}:00' for i in range(24)], state="readonly", width=50)
  from_time.pack(pady=5)

  tk.Label(dashboard_frame, text="Select To Time:", font=("Arial", 14), bg="#ffffff", fg="black").pack(pady=10)
  global to_time
  to_time = ttk.Combobox(dashboard_frame, values=[f'{i:02d}:00' for i in range(24)], state="readonly", width=50)
  to_time.pack(pady=5)

  tk.Label(dashboard_frame, text="Enter Number of Clusters:", font=("Arial", 14), bg="#ffffff", fg="black").pack(pady=10)
  global num_clusters_var
  num_clusters_var = tk.IntVar(value=3)
  num_clusters_entry = tk.Entry(dashboard_frame, textvariable=num_clusters_var, font=("Arial", 14), width=5)
  num_clusters_entry.pack(pady=5)

  process_button = tk.Button(dashboard_frame, text="Process", font=("Arial", 14), command=process_data, bg="#4CAF50", fg="black")
  process_button.pack(pady=20)

  logout_button = tk.Button(dashboard_frame, text="Logout", font=("Arial", 14), command=show_login_form, bg="#f44336", fg="black")
  logout_button.pack(pady=20)

def get_csv_files():
  files = [f for f in os.listdir() if f.endswith('.csv')]
  return files

def process_data():
  try:
    filename = csv_var.get()
    if filename:
      data = pd.read_csv(filename, delimiter=';', on_bad_lines='skip')
      data.columns = [col.strip() for col in data.columns]

      # Debugging: print the columns to check if they are correctly read
      print(f"Columns in {filename}: {data.columns.tolist()}")

      # Check if columns are correctly split
      if len(data.columns) == 1:
        # Retry with comma delimiter if single column detected
        data = pd.read_csv(filename, delimiter=',', on_bad_lines='skip')
        data.columns = [col.strip() for col in data.columns]
        print(f"Retrying with comma delimiter. Columns in {filename}: {data.columns.tolist()}")

      field = field_dropdown.get()

      date_column = 'Date' if 'Date' in data.columns else 'Datum'
      time_column = 'Time' if 'Time' in data.columns else 'Uhrzeit'

      if date_column not in data.columns or time_column not in data.columns:
        raise ValueError("Date or Time column not found in the CSV file")

      data[date_column] = pd.to_datetime(data[date_column], format='%d/%m/%y', dayfirst=True, errors='coerce')
      data[time_column] = pd.to_datetime(data[time_column], format='%H:%M', errors='coerce').dt.time

      from_date_val = from_date.get_date()
      to_date_val = to_date.get_date()
      from_time_val = from_time.get()
      to_time_val = to_time.get()

      print(f"Filtering data from {from_date_val} to {to_date_val} and time from {from_time_val} to {to_time_val}")

      # Convert Date column to datetime.date for comparison
      data[date_column] = data[date_column].dt.date

      mask = (data[date_column] >= from_date_val) & (data[date_column] <= to_date_val)
      data_filtered = data.loc[mask]

      if from_time_val:
        from_time_val = datetime.strptime(from_time_val, '%H:%M').time()
        data_filtered = data_filtered[data_filtered[time_column] >= from_time_val]

      if to_time_val:
        to_time_val = datetime.strptime(to_time_val, '%H:%M').time()
        data_filtered = data_filtered[data_filtered[time_column] <= to_time_val]

      print(f"Data after date and time filtering: {data_filtered}")

      # Ensure the selected field is a string
      if not pd.api.types.is_string_dtype(data_filtered[field]):
        data_filtered[field] = data_filtered[field].astype(str)

      # Clean the selected field to handle commas and periods
      data_filtered[field] = data_filtered[field].str.replace(',', '').str.replace('.', '')
      data_filtered[field] = pd.to_numeric(data_filtered[field], errors='coerce')
      data_filtered = data_filtered.dropna(subset=[field])

      # Check if all values in the field are the same
      if data_filtered[field].nunique() == 1:
        raise ValueError("All values in the selected field are the same.")

      print(f"Data after cleaning field '{field}': {data_filtered}")

      if not data_filtered.empty:
        show_output_screen(data_filtered, field, data, data_filtered, from_date_val, to_date_val, num_clusters_var.get())
      else:
        messagebox.showwarning("Warning", "No data available for selected filters")
    else:
      messagebox.showerror("Error", "No CSV file selected")
  except Exception as e:
    messagebox.showerror("Error", f"Failed to process data\n{str(e)}")

def update_fields_dropdown(event):
  filename = csv_var.get()
  if filename:
    try:
      data = pd.read_csv(filename, delimiter=';', on_bad_lines='skip')
      data.columns = [col.strip() for col in data.columns]

      # Debugging: print the columns to check if they are correctly read
      print(f"Columns in {filename}: {data.columns.tolist()}")

      # Check if columns are correctly split
      if len(data.columns) == 1:
        # Retry with comma delimiter if single column detected
        data = pd.read_csv(filename, delimiter=',', on_bad_lines='skip')
        data.columns = [col.strip() for col in data.columns]
        print(f"Retrying with comma delimiter. Columns in {filename}: {data.columns.tolist()}")

      date_column = 'Date' if 'Date' in data.columns else 'Datum'
      time_column = 'Time' if 'Time' in data.columns else 'Uhrzeit'
      data[date_column] = pd.to_datetime(data[date_column], format='%d/%m/%y', dayfirst=True, errors='coerce')
      data[time_column] = pd.to_datetime(data[time_column], format='%H:%M', errors='coerce').dt.time

      columns = [col for col in data.columns if col not in ['No.', date_column, time_column]]
      field_dropdown['values'] = columns
    except Exception as e:
      messagebox.showerror("Error", f"Failed to load {filename}\n{str(e)}")

def save_plot_as_png(fig):
  file_path = asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
  if file_path:
    fig.savefig(file_path)
    messagebox.showinfo("Success", f"Plot saved as PNG to {file_path}")

def save_raw_data_as_csv(data):
  file_path = asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
  if file_path:
    data.to_csv(file_path, index=False)
    messagebox.showinfo("Success", f"Raw data saved as CSV to {file_path}")

def save_aggregated_data_as_csv(aggregated_data):
  file_path = asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
  if file_path:
    aggregated_data.to_csv(file_path, index=False)
    messagebox.showinfo("Success", f"Aggregated data saved as CSV to {file_path}")

def show_output_screen(data, field, initial_data, filtered_data, from_date_val, to_date_val, num_clusters):
  output_window = tk.Toplevel(root)
  output_window.title("Clustering Results")
  output_window.geometry("1440x900")

  container = tk.Frame(output_window)
  container.pack(fill=tk.BOTH, expand=True)

  canvas = tk.Canvas(container)
  h_scrollbar = ttk.Scrollbar(container, orient="horizontal", command=canvas.xview)
  v_scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
  scrollable_frame = tk.Frame(canvas)

  scrollable_frame.bind(
    "<Configure>",
    lambda e: canvas.configure(
      scrollregion=canvas.bbox("all")
    )
  )

  canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
  canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)

  h_scrollbar.pack(side="bottom", fill="x")
  v_scrollbar.pack(side="right", fill="y")
  canvas.pack(side="left", fill="both", expand=True)

  # Aggregating data by day for clustering
  data['Datetime'] = pd.to_datetime(data['Date'].astype(str) + ' ' + data['Time'].astype(str))
  data.set_index('Datetime', inplace=True)
  aggregated_data = data[field].resample('D').mean().reset_index()

  # Apply clustering on the aggregated data
  kmeans = KMeans(n_clusters=num_clusters, random_state=0, n_init=10)
  aggregated_data['KMeans_Cluster'] = kmeans.fit_predict(aggregated_data[[field]])

  kmedoids = KMedoids(n_clusters=num_clusters, random_state=0)
  aggregated_data['KMedoids_Cluster'] = kmedoids.fit_predict(aggregated_data[[field]])

  hierarchical = AgglomerativeClustering(n_clusters=num_clusters)
  aggregated_data['Hierarchical_Cluster'] = hierarchical.fit_predict(aggregated_data[[field]])

  final_data_points = len(aggregated_data)

  # Error analysis
  kmeans_silhouette = silhouette_score(aggregated_data[[field]], aggregated_data['KMeans_Cluster']) if len(aggregated_data['KMeans_Cluster'].unique()) > 1 else 'N/A'
  kmeans_davies_bouldin = davies_bouldin_score(aggregated_data[[field]], aggregated_data['KMeans_Cluster']) if len(aggregated_data['KMeans_Cluster'].unique()) > 1 else 'N/A'

  kmedoids_silhouette = silhouette_score(aggregated_data[[field]], aggregated_data['KMedoids_Cluster']) if len(aggregated_data['KMedoids_Cluster'].unique()) > 1 else 'N/A'
  kmedoids_davies_bouldin = davies_bouldin_score(aggregated_data[[field]], aggregated_data['KMedoids_Cluster']) if len(aggregated_data['KMedoids_Cluster'].unique()) > 1 else 'N/A'

  hierarchical_silhouette = silhouette_score(aggregated_data[[field]], aggregated_data['Hierarchical_Cluster']) if len(aggregated_data['Hierarchical_Cluster'].unique()) > 1 else 'N/A'
  hierarchical_davies_bouldin = davies_bouldin_score(aggregated_data[[field]], aggregated_data['Hierarchical_Cluster']) if len(aggregated_data['Hierarchical_Cluster'].unique()) > 1 else 'N/A'

  error_analysis_text = f"""
    K-means Clustering:
    Silhouette Score: {kmeans_silhouette}
    Davies-Bouldin Index: {kmeans_davies_bouldin}

    K-medoids Clustering:
    Silhouette Score: {kmedoids_silhouette}
    Davies-Bouldin Index: {kmedoids_davies_bouldin}

    Hierarchical Clustering:
    Silhouette Score: {hierarchical_silhouette}
    Davies-Bouldin Index: {hierarchical_davies_bouldin}
    """
  tk.Label(scrollable_frame, text=error_analysis_text, font=("Arial", 12), justify=tk.LEFT).pack(pady=10)

  fig, ax = plt.subplots(4, 2, figsize=(14, 28))

  ax[0, 0].plot(data.index, data[field], label='Hourly Average', alpha=0.5)
  ax[0, 0].set_title('Raw Data (Line Plot)')
  ax[0, 0].set_xlabel('Datetime')
  ax[0, 0].set_ylabel(field)
  ax[0, 0].legend()
  ax[0, 0].tick_params(axis='x', rotation=45)
  ax[0, 0].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f'{int(x):,}'))
  ax[0, 0].text(0.95, 0.01, f"n={len(data)}", verticalalignment='bottom', horizontalalignment='right', transform=ax[0, 0].transAxes, color='black', fontsize=12)

  ax[0, 1].scatter(data.index, data[field], c='blue', s=10, alpha=0.5)
  ax[0, 1].set_title('Raw Data (Scatter Plot)')
  ax[0, 1].set_xlabel('Datetime')
  ax[0, 1].set_ylabel(field)
  ax[0, 1].tick_params(axis='x', rotation=45)
  ax[0, 1].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f'{int(x):,}'))
  ax[0, 1].text(0.95, 0.01, f"n={len(data)}", verticalalignment='bottom', horizontalalignment='right', transform=ax[0, 1].transAxes, color='black', fontsize=12)

  colors = ['red', 'green', 'blue', 'orange', 'purple', 'cyan', 'magenta']

  for cluster in aggregated_data['KMeans_Cluster'].unique():
    cluster_data = aggregated_data[aggregated_data['KMeans_Cluster'] == cluster]
    ax[1, 0].plot(cluster_data['Datetime'], cluster_data[field], label=f'Cluster {cluster}', alpha=0.5, color=colors[cluster % len(colors)])
  ax[1, 0].set_title('K-means Clusters (Line Plot)')
  ax[1, 0].set_xlabel('Datetime')
  ax[1, 0].set_ylabel(field)
  ax[1, 0].legend()
  ax[1, 0].tick_params(axis='x', rotation=45)
  ax[1, 0].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f'{int(x):,}'))
  ax[1, 0].text(0.95, 0.01, f"n={final_data_points}", verticalalignment='bottom', horizontalalignment='right', transform=ax[1, 0].transAxes, color='black', fontsize=12)

  for cluster in aggregated_data['KMeans_Cluster'].unique():
    cluster_data = aggregated_data[aggregated_data['KMeans_Cluster'] == cluster]
    ax[1, 1].scatter(cluster_data['Datetime'], cluster_data[field], label=f'Cluster {cluster}', alpha=0.5, color=colors[cluster % len(colors)])
  for i, center in enumerate(kmeans.cluster_centers_):
    ax[1, 1].scatter(aggregated_data['Datetime'].iloc[0], center, c='red', marker='x', s=100)
    ax[1, 1].text(aggregated_data['Datetime'].iloc[0], center, f'{int(center[0]):,}\n(n={sum(aggregated_data["KMeans_Cluster"] == i)})', color='red', fontsize=8)
  ax[1, 1].set_title('K-means Clustering Results (Scatter Plot)')
  ax[1, 1].set_xlabel('Datetime')
  ax[1, 1].set_ylabel(field)
  ax[1, 1].tick_params(axis='x', rotation=45)
  ax[1, 1].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f'{int(x):,}'))
  ax[1, 1].text(0.95, 0.01, f"n={final_data_points}", verticalalignment='bottom', horizontalalignment='right', transform=ax[1, 1].transAxes, color='black', fontsize=12)

  for cluster in aggregated_data['KMedoids_Cluster'].unique():
    cluster_data = aggregated_data[aggregated_data['KMedoids_Cluster'] == cluster]
    ax[2, 0].plot(cluster_data['Datetime'], cluster_data[field], label=f'Cluster {cluster}', alpha=0.5, color=colors[cluster % len(colors)])
  ax[2, 0].set_title('K-medoids Clusters (Line Plot)')
  ax[2, 0].set_xlabel('Datetime')
  ax[2, 0].set_ylabel(field)
  ax[2, 0].legend()
  ax[2, 0].tick_params(axis='x', rotation=45)
  ax[2, 0].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f'{int(x):,}'))
  ax[2, 0].text(0.95, 0.01, f"n={final_data_points}", verticalalignment='bottom', horizontalalignment='right', transform=ax[2, 0].transAxes, color='black', fontsize=12)

  for cluster in aggregated_data['KMedoids_Cluster'].unique():
    cluster_data = aggregated_data[aggregated_data['KMedoids_Cluster'] == cluster]
    ax[2, 1].scatter(cluster_data['Datetime'], cluster_data[field], label=f'Cluster {cluster}', alpha=0.5, color=colors[cluster % len(colors)])
  for i, center in enumerate(kmedoids.cluster_centers_):
    ax[2, 1].scatter(aggregated_data['Datetime'].iloc[0], center, c='red', marker='x', s=100)
    ax[2, 1].text(aggregated_data['Datetime'].iloc[0], center, f'{int(center[0]):,}\n(n={sum(aggregated_data["KMedoids_Cluster"] == i)})', color='red', fontsize=8)
  ax[2, 1].set_title('K-medoids Clustering Results (Scatter Plot)')
  ax[2, 1].set_xlabel('Datetime')
  ax[2, 1].set_ylabel(field)
  ax[2, 1].tick_params(axis='x', rotation=45)
  ax[2, 1].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f'{int(x):,}'))
  ax[2, 1].text(0.95, 0.01, f"n={final_data_points}", verticalalignment='bottom', horizontalalignment='right', transform=ax[2, 1].transAxes, color='black', fontsize=12)

  for cluster in aggregated_data['Hierarchical_Cluster'].unique():
    cluster_data = aggregated_data[aggregated_data['Hierarchical_Cluster'] == cluster]
    ax[3, 0].plot(cluster_data['Datetime'], cluster_data[field], label=f'Cluster {cluster}', alpha=0.5, color=colors[cluster % len(colors)])
  ax[3, 0].set_title('Hierarchical Clusters (Line Plot)')
  ax[3, 0].set_xlabel('Datetime')
  ax[3, 0].set_ylabel(field)
  ax[3, 0].legend()
  ax[3, 0].tick_params(axis='x', rotation=45)
  ax[3, 0].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f'{int(x):,}'))
  ax[3, 0].text(0.95, 0.01, f"n={final_data_points}", verticalalignment='bottom', horizontalalignment='right', transform=ax[3, 0].transAxes, color='black', fontsize=12)

  for cluster in aggregated_data['Hierarchical_Cluster'].unique():
    cluster_data = aggregated_data[aggregated_data['Hierarchical_Cluster'] == cluster]
    ax[3, 1].scatter(cluster_data['Datetime'], cluster_data[field], label=f'Cluster {cluster}', alpha=0.5, color=colors[cluster % len(colors)])
  ax[3, 1].set_title('Hierarchical Clustering Results (Scatter Plot)')
  ax[3, 1].set_xlabel('Datetime')
  ax[3, 1].set_ylabel(field)
  ax[3, 1].tick_params(axis='x', rotation=45)
  ax[3, 1].yaxis.set_major_formatter(plt.FuncFormatter(lambda x, pos: f'{int(x):,}'))
  ax[3, 1].text(0.95, 0.01, f"n={final_data_points}", verticalalignment='bottom', horizontalalignment='right', transform=ax[3, 1].transAxes, color='black', fontsize=12)

  plt.tight_layout()

  canvas_figure = FigureCanvasTkAgg(fig, master=scrollable_frame)
  canvas_figure.draw()
  canvas_figure.get_tk_widget().pack()

  # Add buttons for downloading PNG plot, raw data CSV, and aggregated data CSV
  button_frame = tk.Frame(scrollable_frame)
  button_frame.pack(pady=20)

  download_png_button = tk.Button(button_frame, text="Download PNG of Plot", font=("Arial", 12), command=lambda: save_plot_as_png(fig), bg="#4CAF50", fg="black")
  download_png_button.pack(side=tk.LEFT, padx=5)

  download_raw_csv_button = tk.Button(button_frame, text="Download Raw Data CSV", font=("Arial", 12), command=lambda: save_raw_data_as_csv(initial_data), bg="#2196F3", fg="black")
  download_raw_csv_button.pack(side=tk.LEFT, padx=5)

  download_aggregated_csv_button = tk.Button(button_frame, text="Download Aggregated Data CSV", font=("Arial", 12), command=lambda: save_aggregated_data_as_csv(aggregated_data), bg="#FF9800", fg="black")
  download_aggregated_csv_button.pack(side=tk.LEFT, padx=5)

  # Add Continue button
  continue_button = tk.Button(output_window, text="Continue", font=("Arial", 14), command=output_window.destroy, bg="#4CAF50", fg="black")
  continue_button.pack(pady=20)

def clear_window():
  for widget in root.winfo_children():
    widget.destroy()

if __name__ == "__main__":
  root = tk.Tk()
  root.title("Data Visualization Dashboard")
  root.geometry("800x600")

  initialize_db()
  show_login_form()

  root.mainloop()

