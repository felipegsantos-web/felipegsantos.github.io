# Typography of the built pages. The data files and templates keep straight quotes and plain hyphens; here the visible text gets
#   * curly quotes and apostrophes;
#   * no line break inside compounds with a short first part and inside ranges: far-right, Covid-19, 902-926.
# Attributes, <title>, scripts (the JSON-LD included), styles and comments are left alone.
module Typography
  TOKEN = %r{<!--.*?-->|<(script|style|title|textarea)\b.*?</\1>|<[^>]*>|[^<]+}mi
  INLINE = /\A<\/?(a|abbr|b|cite|em|i|q|small|span|strong|sub|sup|time|wbr)\b/i
  COMPOUND = /(?<![\p{L}\d-])[\p{L}\d]{1,5}(?:-[\p{L}\d]+)+(?![\p{L}\d-])/
  OPENS_AFTER = /[\s(\[“‘\/–—-]/

  def self.apply(html)
    before = nil       # last visible character of the same block
    in_option = false  # no tags are allowed inside <option>
    html.gsub(TOKEN) do |token|
      if token.start_with?("<")
        before = nil unless token.match?(INLINE)
        in_option = !token.start_with?("</") if token.match?(%r{\A</?option\b}i)
        token
      else
        text, before = curl(token.gsub("&quot;", '"').gsub(/&#39;|&apos;/, "'"), before)
        in_option ? text : text.gsub(COMPOUND) { |word| %(<span class="nobr">#{word}</span>) }
      end
    end
  end

  def self.curl(text, before)
    out = text.each_char.map do |char|
      opens = before.nil? || before.match?(OPENS_AFTER)
      char = { '"' => opens ? "“" : "”", "'" => opens ? "‘" : "’" }.fetch(char, char)
      before = char
    end
    [out.join, before]
  end
end

if defined?(Jekyll)
  Jekyll::Hooks.register :pages, :post_render do |page|
    page.output = Typography.apply(page.output) if page.output_ext == ".html"
  end
end
