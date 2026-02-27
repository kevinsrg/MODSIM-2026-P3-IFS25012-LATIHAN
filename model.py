import random
import numpy as np
import pandas as pd
import simpy
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class Config:
    NUM_MAHASISWA: int = 500
    NUM_STAFF_PER_KELOMPOK: int = 2
    NUM_KELOMPOK: int = 2
    MIN_SERVICE_TIME: float = 1.0
    MAX_SERVICE_TIME: float = 3.0
    MEAN_INTERARRIVAL: float = 120 / 500
    START_HOUR: int = 8
    START_MINUTE: int = 0
    RANDOM_SEED: int = 42


class KantinPrasmananDES:
    def __init__(self, config: Config):
        self.config = config
        self.env = simpy.Environment()
        self.kelompok_staff = [
            simpy.Resource(self.env, capacity=config.NUM_STAFF_PER_KELOMPOK)
            for _ in range(config.NUM_KELOMPOK)
        ]
        self.antrian = simpy.Store(self.env)
        self.statistics = {
            'mahasiswa_data': [],
            'queue_lengths': [],
            'queue_times': [],
            'service_times': [],
            'utilization': {i: [] for i in range(config.NUM_KELOMPOK)}
        }
        self.start_time = datetime(2024, 1, 1, config.START_HOUR, config.START_MINUTE)
        random.seed(config.RANDOM_SEED)
        np.random.seed(config.RANDOM_SEED)

    def waktu_ke_jam(self, waktu_simulasi: float) -> datetime:
        return self.start_time + timedelta(minutes=waktu_simulasi)

    def generate_service_time(self) -> float:
        return random.uniform(self.config.MIN_SERVICE_TIME, self.config.MAX_SERVICE_TIME)

    def generate_interarrival_time(self) -> float:
        return random.expovariate(1.0 / self.config.MEAN_INTERARRIVAL)

    def proses_mahasiswa(self, mahasiswa_id: int):
        waktu_datang = self.env.now
        yield self.antrian.put(mahasiswa_id)
        self.statistics['queue_lengths'].append({'time': self.env.now, 'queue_length': len(self.antrian.items)})

        kelompok_terpilih = None
        while kelompok_terpilih is None:
            for i, kelompok in enumerate(self.kelompok_staff):
                if kelompok.count < kelompok.capacity:
                    kelompok_terpilih = i
                    break
            if kelompok_terpilih is None:
                yield self.env.timeout(0.01)

        yield self.antrian.get()
        waktu_mulai_layanan = self.env.now
        waktu_tunggu = waktu_mulai_layanan - waktu_datang

        with self.kelompok_staff[kelompok_terpilih].request() as request:
            yield request
            self.statistics['utilization'][kelompok_terpilih].append({'time': self.env.now, 'in_use': self.kelompok_staff[kelompok_terpilih].count})
            service_time = self.generate_service_time()
            yield self.env.timeout(service_time)
            waktu_selesai = self.env.now

            self.statistics['mahasiswa_data'].append({
                'id': mahasiswa_id,
                'waktu_datang': waktu_datang,
                'waktu_mulai': waktu_mulai_layanan,
                'waktu_selesai': waktu_selesai,
                'waktu_tunggu': waktu_tunggu,
                'waktu_layanan': service_time,
                'kelompok': kelompok_terpilih,
                'jam_datang': self.waktu_ke_jam(waktu_datang),
                'jam_selesai': self.waktu_ke_jam(waktu_selesai)
            })

            self.statistics['queue_times'].append(waktu_tunggu)
            self.statistics['service_times'].append(service_time)

    def proses_kedatangan(self):
        for i in range(self.config.NUM_MAHASISWA):
            self.env.process(self.proses_mahasiswa(i))
            if i < self.config.NUM_MAHASISWA - 1:
                interarrival = self.generate_interarrival_time()
                yield self.env.timeout(interarrival)

    def run_simulation(self):
        self.env.process(self.proses_kedatangan())
        self.env.run()
        return self.analyze_results()

    def analyze_results(self):
        if not self.statistics['mahasiswa_data']:
            return None, None
        df = pd.DataFrame(self.statistics['mahasiswa_data'])
        results = {
            'total_mahasiswa': len(df),
            'waktu_selesai_terakhir': df['waktu_selesai'].max(),
            'jam_selesai_terakhir': self.waktu_ke_jam(df['waktu_selesai'].max()),
            'avg_waktu_tunggu': df['waktu_tunggu'].mean(),
            'max_waktu_tunggu': df['waktu_tunggu'].max(),
            'min_waktu_tunggu': df['waktu_tunggu'].min(),
            'std_waktu_tunggu': df['waktu_tunggu'].std(),
            'avg_waktu_layanan': df['waktu_layanan'].mean(),
            'total_waktu_layanan': df['waktu_layanan'].sum(),
            'utilisasi_kelompok': {},
            'distribusi_jam': self.calculate_hourly_distribution(df)
        }

        total_simulation_time = df['waktu_selesai'].max()
        for kelompok in range(self.config.NUM_KELOMPOK):
            kelompok_df = df[df['kelompok'] == kelompok]
            if len(kelompok_df) > 0:
                total_service_time = kelompok_df['waktu_layanan'].sum()
                utilisation = (total_service_time / (total_simulation_time * self.config.NUM_STAFF_PER_KELOMPOK)) * 100
                results['utilisasi_kelompok'][kelompok] = utilisation
            else:
                results['utilisasi_kelompok'][kelompok] = 0

        return results, df

    def calculate_hourly_distribution(self, df):
        df['jam'] = df['jam_selesai'].dt.hour
        hourly = df.groupby('jam').size().reset_index(name='jumlah')
        return dict(zip(hourly['jam'], hourly['jumlah']))
