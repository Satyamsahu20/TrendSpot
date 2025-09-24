import React, { useEffect, useState } from "react";

function App() {
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [category, setCategory] = useState("");
  const [sentiment, setSentiment] = useState("");
  const [keyword, setKeyword] = useState("");

  const fetchArticles = async () => {
    setLoading(true);
    try {
      let url = "http://127.0.0.1:8000/articles?";
      if (category) url += `category=${category}&`;
      if (sentiment) url += `sentiment=${sentiment}&`;
      if (keyword) url += `keyword=${keyword}&`;

      const res = await fetch(url);
      const data = await res.json();
      setArticles(data);
    } catch (err) {
      console.error("Error fetching articles:", err);
    }
    setLoading(false);
  };

  const fetchNewArticles = async () => {
    setLoading(true);
    try {
      await fetch("http://127.0.0.1:8000/fetch-articles", { method: "POST" });
      fetchArticles();
    } catch (err) {
      console.error("Error fetching new articles:", err);
    }
    setLoading(false);
  };

  const clearFilters = () => {
    setCategory("");
    setSentiment("");
    setKeyword("");
    fetchArticles();
  };

  useEffect(() => {
    fetchArticles();
  }, []);

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <h1 className="text-3xl font-bold mb-6 text-center">📰 TrendSpot</h1>

      {/* Controls */}
      <div className="flex flex-wrap justify-center gap-4 mb-6">
        <input
          type="text"
          placeholder="Search keyword..."
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          className="border px-3 py-2 rounded w-64"
        />

        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="border px-3 py-2 rounded"
        >
          <option value="">All Categories</option>
          <option value="Politics">Politics</option>
          <option value="Sports">Sports</option>
          <option value="Technology">Technology</option>
          <option value="Health">Health</option>
          <option value="Business">Business</option>
        </select>

        <select
          value={sentiment}
          onChange={(e) => setSentiment(e.target.value)}
          className="border px-3 py-2 rounded"
        >
          <option value="">All Sentiments</option>
          <option value="Positive">Positive</option>
          <option value="Neutral">Neutral</option>
          <option value="Negative">Negative</option>
        </select>

        <button
          onClick={fetchArticles}
          className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
        >
          Apply Filters
        </button>

        <button
          onClick={clearFilters}
          className="bg-gray-600 text-white px-4 py-2 rounded hover:bg-gray-700"
        >
          Clear
        </button>

        <button
          onClick={fetchNewArticles}
          className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
        >
          Fetch New Articles
        </button>
      </div>

      {loading && <p className="text-center">Loading...</p>}

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {articles.map((article) => (
          <div
            key={article.id}
            className="bg-white shadow-md rounded-lg p-4 hover:shadow-lg transition"
          >
            <h2 className="text-xl font-semibold mb-2">{article.title}</h2>
            <p className="text-gray-700 mb-3">{article.summary}</p>
            <a
              href={article.link}
              target="_blank"
              rel="noopener noreferrer"
              className="text-blue-600 hover:underline mb-2 block"
            >
              Read more
            </a>

            <div className="flex justify-between items-center mt-2">
              <span
                className={`inline-block px-3 py-1 text-sm font-medium rounded-full ${
                  article.category === "Politics"
                    ? "bg-red-100 text-red-800"
                    : article.category === "Business"
                    ? "bg-yellow-100 text-yellow-800"
                    : article.category === "Technology"
                    ? "bg-blue-100 text-blue-800"
                    : article.category === "Health"
                    ? "bg-green-100 text-green-800"
                    : article.category === "Sports"
                    ? "bg-purple-100 text-purple-800"
                    : "bg-gray-200 text-gray-800"
                }`}
              >
                {article.category}
              </span>

              <span
                className={
                  article.sentiment === "Positive"
                    ? "text-green-600 font-medium"
                    : article.sentiment === "Negative"
                    ? "text-red-600 font-medium"
                    : "text-gray-600 font-medium"
                }
              >
                {article.sentiment}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
