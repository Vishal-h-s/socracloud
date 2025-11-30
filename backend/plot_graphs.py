import pandas as pd
import matplotlib.pyplot as plt

def generate_report():
    try:
        df = pd.read_csv('backend/benchmark_logs.csv')
    except:
        print("No logs found yet.")
        return

    # Graph 1: Cloud vs Local Latency
    plt.figure(figsize=(10, 6))
    avg_times = df.groupby('Model_Type')['Execution_Time_Sec'].mean()
    avg_times.plot(kind='bar', color=['skyblue', 'salmon'])
    plt.title('Average Latency: Google Gemini vs Local Llama')
    plt.ylabel('Seconds')
    plt.savefig('latency_report.png')
    print("Generated latency_report.png")

    # Graph 2: Complexity vs Time
    plt.figure(figsize=(10, 6))
    plt.scatter(df['Complexity_Score'], df['Execution_Time_Sec'], alpha=0.5)
    plt.title('Code Complexity vs. Analysis Time')
    plt.xlabel('Cyclomatic Complexity')
    plt.ylabel('Processing Time (s)')
    plt.savefig('complexity_report.png')
    print("Generated complexity_report.png")

if __name__ == "__main__":
    generate_report()