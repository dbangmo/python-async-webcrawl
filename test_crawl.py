import unittest
from crawl import (
    normalize_url, 
    get_heading_from_html, 
    get_first_paragraph_from_html, 
    get_urls_from_html, 
    get_images_from_html,
    extract_page_data
)
                  
class TestCrawl(unittest.TestCase):
    def test_normalize_url_protocol(self):
        """Should remove https://"""
        actual = normalize_url("https://blog.boot.dev/path")
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_slash(self):
        """Should remove trailing slashes"""
        actual = normalize_url("https://blog.boot.dev/path/")
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_http(self):
        """Should handle http the same as https"""
        actual = normalize_url("http://blog.boot.dev/path")
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_no_path(self):
        """Should handle a bare domain"""
        actual = normalize_url("https://blog.boot.dev")
        expected = "blog.boot.dev"
        self.assertEqual(actual, expected)

    def test_normalize_capitalize(self):
        """Should lowercase the entire URL"""
        input_url = "https://BLOG.boot.dev/PATH/"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

#assignment on extracting
    def test_get_heading_fallback_h2(self):
        html = "<html><body><h2>Subtitle</h2></body></html>"
        self.assertEqual(get_heading_from_html(html), "Subtitle")

    def test_get_heading_none(self):
        html = "<html><body><span>No heading here</span></body></html>"
        self.assertEqual(get_heading_from_html(html), "")

    def test_get_first_paragraph(self):
        html = "<html><body><p>First para</p><p>Second para</p></body></html>"
        self.assertEqual(get_first_paragraph_from_html(html), "First para")

    def test_get_paragraph_none(self):
        html = "<html><body></body></html>"
        self.assertEqual(get_first_paragraph_from_html(html), "")

# tests for url
    # Tests for get_urls_from_html
    def test_get_urls_absolute(self):
        input_url = "https://blog.boot.dev"
        input_body = '<html><body><a href="https://boot.dev">Home</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://boot.dev"]
        self.assertEqual(actual, expected)

    def test_get_urls_relative(self):
        input_url = "https://blog.boot.dev"
        input_body = '<html><body><a href="/path/one">Path</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/path/one"]
        self.assertEqual(actual, expected)

    def test_get_urls_multiple(self):
        input_url = "https://blog.boot.dev"
        input_body = '<html><body><a href="/one">1</a><a href="https://other.com">2</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/one", "https://other.com"]
        self.assertEqual(actual, expected)

    # Tests for get_images_from_html
    def test_get_images_relative(self):
        input_url = "https://boot.dev"
        input_body = '<html><body><img src="/logo.png"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://boot.dev/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_no_src(self):
        """Should ignore img tags that are missing a src attribute"""
        input_url = "https://boot.dev"
        input_body = '<html><body><img></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    def test_get_images_mixed(self):
        input_url = "https://boot.dev"
        input_body = '<html><body><img src="https://cdn.com/cat.jpg"><img src="/dog.png"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://cdn.com/cat.jpg", "https://boot.dev/dog.png"]
        self.assertEqual(actual, expected)


    def test_extract_page_data_complete(self):
        input_url = "https://boot.dev"
        input_body = """
        <html>
            <body>
                <h1>Backend Magic</h1>
                <p>Learn to code servers.</p>
                <a href="/courses">Courses</a>
                <img src="/logo.png">
            </body>
        </html>
        """
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://boot.dev",
            "heading": "Backend Magic",
            "first_paragraph": "Learn to code servers.",
            "outgoing_links": ["https://boot.dev/courses"],
            "image_urls": ["https://boot.dev/logo.png"]
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_empty(self):
        """Should return empty strings/lists if no tags are found"""
        input_url = "https://empty.com"
        input_body = "<html><body></body></html>"
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://empty.com",
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": []
        }
        self.assertEqual(actual, expected)  

if __name__ == "__main__":
    unittest.main()