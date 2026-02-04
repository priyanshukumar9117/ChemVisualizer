import { useState, useEffect } from 'react'
import axios from 'axios'
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend,
} from 'chart.js'
import { Bar } from 'react-chartjs-2'

ChartJS.register(
    CategoryScale,
    LinearScale,
    BarElement,
    Title,
    Tooltip,
    Legend
)

function App() {
    const [datasets, setDatasets] = useState([])
    const [selectedDataset, setSelectedDataset] = useState(null)
    const [loading, setLoading] = useState(false)
    const [file, setFile] = useState(null)

    useEffect(() => {
        fetchDatasets()
    }, [])

    const fetchDatasets = async () => {
        try {
            const res = await axios.get('/api/datasets/')
            setDatasets(res.data)
            if (res.data.length > 0 && !selectedDataset) {
                fetchDatasetDetails(res.data[0].id)
            }
        } catch (err) {
            console.error(err)
        }
    }

    const fetchDatasetDetails = async (id) => {
        setLoading(true)
        try {
            const res = await axios.get(`/api/datasets/${id}/`)
            setSelectedDataset(res.data)
        } catch (err) {
            console.error(err)
        }
        setLoading(false)
    }

    const handleUpload = async () => {
        if (!file) return
        const formData = new FormData()
        formData.append('file', file)

        setLoading(true)
        try {
            const res = await axios.post('/api/datasets/', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            })
            await fetchDatasets()
            setSelectedDataset(res.data)
            setFile(null)
        } catch (err) {
            alert("Upload failed: " + (err.response?.data?.error || err.message))
        }
        setLoading(false)
    }

    const chartData = selectedDataset?.summary ? {
        labels: Object.keys(selectedDataset.summary.count_by_type),
        datasets: [
            {
                label: 'Count by Type',
                data: Object.values(selectedDataset.summary.count_by_type),
                backgroundColor: 'rgba(53, 162, 235, 0.5)',
            },
        ],
    } : null

    // Stats Chart (Avg values)
    const statsData = selectedDataset?.summary ? {
        labels: ['Flowrate', 'Pressure', 'Temperature'],
        datasets: [{
            label: 'Average Values',
            data: [
                selectedDataset.summary.avg_flowrate,
                selectedDataset.summary.avg_pressure,
                selectedDataset.summary.avg_temperature
            ],
            backgroundColor: [
                'rgba(255, 99, 132, 0.5)',
                'rgba(54, 162, 235, 0.5)',
                'rgba(255, 206, 86, 0.5)',
            ]
        }]
    } : null

    return (
        <div className="container">
            <header>
                <h1>Chemical Equipment Visualizer</h1>
            </header>

            <div className="layout">
                <aside className="sidebar">
                    <h3>Upload New</h3>
                    <div className="upload-box">
                        <input type="file" accept=".csv" onChange={e => setFile(e.target.files[0])} />
                        <button onClick={handleUpload} disabled={!file || loading}>
                            {loading ? 'Uploading...' : 'Upload'}
                        </button>
                    </div>

                    <h3>Recent Datasets</h3>
                    <ul>
                        {datasets.map(d => (
                            <li key={d.id}
                                className={selectedDataset?.id === d.id ? 'active' : ''}
                                onClick={() => fetchDatasetDetails(d.id)}>
                                {new Date(d.uploaded_at).toLocaleString()}
                            </li>
                        ))}
                    </ul>
                </aside>

                <main className="content">
                    {selectedDataset ? (
                        <>
                            <h2>Dataset Analysis</h2>

                            <div className="charts-grid">
                                <div className="chart-card">
                                    <h3>Average Parameters</h3>
                                    {statsData && <Bar data={statsData} />}
                                </div>
                                <div className="chart-card">
                                    <h3>Equipment Distribution</h3>
                                    {chartData && <Bar data={chartData} />}
                                </div>
                            </div>

                            <h3>Equipment List</h3>
                            <div className="table-container">
                                <table>
                                    <thead>
                                        <tr>
                                            <th>Name</th>
                                            <th>Type</th>
                                            <th>Flowrate</th>
                                            <th>Pressure</th>
                                            <th>Temperature</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {selectedDataset.equipments.map(eq => (
                                            <tr key={eq.id}>
                                                <td>{eq.name}</td>
                                                <td>{eq.type}</td>
                                                <td>{eq.flowrate}</td>
                                                <td>{eq.pressure}</td>
                                                <td>{eq.temperature}</td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </>
                    ) : (
                        <p>Select a dataset to view details.</p>
                    )}
                </main>
            </div>
        </div>
    )
}

export default App
