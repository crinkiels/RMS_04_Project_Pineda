import pandas as pd
import numpy as np
import plotly.express as px

class GeothermalPipeline:
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None

    def run_pipeline(self):
        # 1. INGESTION
        self.df = pd.read_csv(self.file_path).dropna()
        
        # Mapping E05 Heavy Diesel Columns
        temp_in = 'E05_HeavyDiesel_Shell_T_In_degC'
        temp_out = 'E05_HeavyDiesel_Shell_T_Out_degC'
        
        # 2. UNIQUE FILTER (Requirement)
        self.df = self.df[self.df[temp_in] > 250].copy()
        self.df['Delta_T'] = self.df[temp_in] - self.df[temp_out]
        
        # 3. STATS
        vals = self.df['Delta_T'].values
        print(f"Mean: {np.mean(vals):.4f} | Var: {np.var(vals):.4f} | Std: {np.std(vals):.4f}")

        # 4. VISUALIZATION SUITE (3 Static + 2 Animated)
        self.generate_visuals(temp_in, temp_out)

    def generate_visuals(self, temp_in, temp_out):
        # --- STATIC 1: Thermal Performance Scatter ---
        fig1 = px.scatter(self.df, x=temp_in, y=temp_out, trendline="ols",
                         title="Static 1: Brine Inlet vs Outlet Performance", template="plotly_dark")
        fig1.write_html("static_1_performance.html")

        # --- STATIC 2: Efficiency Distribution (Histogram) ---
        fig2 = px.histogram(self.df, x="Delta_T", nbins=30, 
                           title="Static 2: Distribution of Thermal Transfer (Delta T)", template="plotly_dark")
        fig2.write_html("static_2_distribution.html")

        # --- STATIC 3: Time-Series Overview ---
        fig3 = px.line(self.df.head(500), x="Time_hr", y="Delta_T", 
                      title="Static 3: Operational Stability Over Time", template="plotly_dark")
        fig3.write_html("static_3_timeseries.html")

        # --- ANIMATED 1: Growing Fouling Line ---
        sample = self.df.head(60).copy()
        sample['Step'] = range(len(sample))
        frames = [sample.iloc[:i].assign(frame=i) for i in range(1, len(sample)+1)]
        anim_df = pd.concat(frames)
        
        fig4 = px.line(anim_df, x="Step", y="Delta_T", animation_frame="frame",
                      title="Animated 1: Real-Time Efficiency Decay", markers=True, template="plotly_dark")
        fig4.update_layout(yaxis_range=[sample['Delta_T'].min()-2, sample['Delta_T'].max()+2])
        fig4.write_html("animated_1_decay.html")

        # --- ANIMATED 2: Temperature Transition ---
        fig5 = px.scatter(anim_df, x=temp_in, y=temp_out, animation_frame="frame",
                         title="Animated 2: Temperature Gradient Shifts", template="plotly_dark")
        fig5.update_layout(xaxis_range=[sample[temp_in].min()-5, sample[temp_in].max()+5],
                          yaxis_range=[sample[temp_out].min()-5, sample[temp_out].max()+5])
        fig5.write_html("animated_2_transition.html")

        print("\nAll 5 Visuals Generated (3 Static, 2 Animated).")

if __name__ == "__main__":
    engineer = GeothermalPipeline('heat_exchanger_fouling_dataset.csv')
    engineer.run_pipeline()