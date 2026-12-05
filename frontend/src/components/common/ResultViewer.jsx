function ResultViewer({title, data}) {
    if(!data) return null;

    return(
        <section className="content-card result-card">
            <h2>{title}</h2>
            <pre className="json-output">
                {JSON.stringify(data, null, 2)}
            </pre>
        </section>
    )
}
export default ResultViewer;