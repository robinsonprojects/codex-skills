require 'yaml'

MAX_BYTES = 262_144
TOKEN_GROUPS = %w[colors typography rounded spacing motion components].freeze
TYPE_FIELDS = %w[fontFamily fontSize fontWeight lineHeight letterSpacing fontFeature fontVariation].freeze
COMPONENT_FIELDS = %w[backgroundColor textColor typography rounded padding size height width].freeze
REFERENCE = /\A\{([^{}]+)\}\z/.freeze

def read_document(path)
  content = File.open(path, File::RDONLY | File::NOFOLLOW | File::NONBLOCK) do |file|
    abort 'Select a regular local document.' unless file.stat.file?
    file.read(MAX_BYTES + 1) || ''
  end.force_encoding(Encoding::UTF_8)
  abort 'Use a UTF-8 document no larger than 256 KiB.' if !content.valid_encoding? || content.bytesize > MAX_BYTES
  content.sub(/\A\uFEFF/, '').lines.map(&:chomp)
end

def validate_keys(node)
  pending = [node]
  until pending.empty?
    current = pending.pop
    if current.is_a?(Psych::Nodes::Mapping)
      keys = current.children.each_slice(2).map(&:first)
      abort 'YAML mapping keys must be scalar.' unless keys.all? { |key| key.is_a?(Psych::Nodes::Scalar) }
      names = keys.map(&:value)
      abort 'Duplicate YAML key.' unless names.uniq.length == names.length
    end
    pending.concat(current.children) if current.children
  end
end

def walk_mapping(map, prefix = [], &block)
  map.each do |key, value|
    abort 'Token keys must be nonempty strings.' unless key.is_a?(String) && !key.strip.empty?
    path = prefix + [key]
    if value.is_a?(Hash)
      walk_mapping(value, path, &block)
    else
      block.call(path, value)
    end
  end
end

def validate_typography(group, path = ['typography'])
  fields = group.keys & TYPE_FIELDS
  if fields.empty?
    group.each do |key, scale|
      child_path = path + [key]
      abort "#{child_path.join('.')} must be a typography mapping." unless scale.is_a?(Hash) && !scale.empty?
      validate_typography(scale, child_path)
    end
  else
    return if (group.keys - TYPE_FIELDS).empty? &&
              group.values.all? { |value| value.is_a?(String) || value.is_a?(Numeric) }
    abort "#{path.join('.')} has invalid typography fields."
  end
end

def validate_components(components)
  components.each do |component, properties|
    abort "Component #{component} must be a mapping." unless properties.is_a?(Hash)
    properties.each do |property, value|
      abort "Unsupported component property: #{component}.#{property}." unless COMPONENT_FIELDS.include?(property)
      if property == 'typography' && value.is_a?(Hash)
        validate_typography(value, ['components', component, property])
      elsif !value.is_a?(String) && !value.is_a?(Numeric)
        abort "Component properties must be scalar: #{component}.#{property}."
      end
    end
  end
end

def lookup(data, reference)
  segments = reference.split('.', -1)
  return nil if segments.any?(&:empty?)

  segments.reduce(data) do |group, key|
    break nil unless group.is_a?(Hash) && group.key?(key)
    group[key]
  end
end

def validate_reference(data, reference)
  visited = {}
  while reference
    abort "Cyclic token reference: #{reference}." if visited[reference]
    visited[reference] = true
    value = lookup(data, reference)
    abort "Unresolved token reference: #{reference}." if value.nil?
    reference = value.is_a?(String) ? value[REFERENCE, 1] : nil
  end
end

def markdown_headings(lines)
  fence = nil
  lines.each_with_object([]) do |line, headings|
    marker = line[/\A {0,3}(`{3,}|~{3,})/, 1]
    if fence
      fence = nil if marker && marker[0] == fence[0] && marker.length >= fence.length &&
                     line.strip == marker
    elsif marker
      fence = marker
    elsif (title = line[/\A##[ \t]+(.+?)\s*\z/, 1])
      headings << title
    end
  end
end

begin
  abort 'Supply one local design document path.' unless ARGV.length == 1
  lines = read_document(ARGV.first)
  closing = lines.drop(1).index('---')
  abort 'Start with a delimited YAML frontmatter block.' unless lines.first == '---' && closing
  frontmatter = lines[1, closing].join("\n")
  yaml = Psych.parse_stream(frontmatter)
  abort 'Expected one YAML document.' unless yaml.children.length == 1
  validate_keys(yaml)
  data = YAML.safe_load(frontmatter, aliases: false)
  abort 'Frontmatter requires a nonempty name.' unless data.is_a?(Hash) && data['name'].is_a?(String) && !data['name'].strip.empty?

  TOKEN_GROUPS.each do |kind|
    next unless data.key?(kind)
    values = data[kind]
    abort "#{kind} must be a mapping." unless values.is_a?(Hash)
    walk_mapping(values, [kind]) do |path, value|
      if %w[colors rounded spacing typography].include?(kind) &&
         !(value.is_a?(String) || (kind != 'colors' && value.is_a?(Numeric)))
        abort "#{path.join('.')} must be a scalar token value."
      end
      reference = value.is_a?(String) ? value[REFERENCE, 1] : nil
      validate_reference(data, reference) if reference
    end
    validate_typography(values) if kind == 'typography'
    validate_components(values) if kind == 'components'
  end

  headings = markdown_headings(lines.drop(closing + 2))
  abort 'The Markdown must start with an Overview section.' unless headings.first == 'Overview'
  abort 'Duplicate Markdown section.' unless headings.map(&:downcase).uniq.length == headings.length
  puts 'Local structure and token reference checks passed.'
rescue Psych::Exception
  abort 'Invalid YAML frontmatter.'
rescue SystemCallError, IOError
  abort 'The local design document could not be read.'
end
