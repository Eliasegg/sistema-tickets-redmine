# Este archivo solo se usa en la base de datos local del laboratorio.
require 'redmine/default_data/loader'
ActiveRecord::Base.transaction do
  carga = Redmine::DefaultData::Loader
  carga.load('es') if carga.no_data?
  Setting.default_language = 'es'
  Setting.rest_api_enabled = '1'
  Setting.login_required = '1'
  Setting.app_title = 'Soporte GTI'
  admin = User.find_by!(login: 'admin')
  User.current = admin
  if admin.check_password?('admin')
    admin.password = ENV.fetch('ADMIN_PASSWORD')
    admin.password_confirmation = admin.password
    admin.must_change_passwd = false
    admin.language = 'es'
    admin.save!
  end
  proyecto = Project.find_by(identifier: 'soporte-gti')
  unless proyecto
    proyecto = Project.new(name: 'Soporte GTI', identifier: 'soporte-gti', is_public: false)
    proyecto.trackers = Tracker.all.to_a
    proyecto.enabled_module_names = %w[issue_tracking time_tracking]
    proyecto.save!
  end
  portal = User.find_by(login: 'portal-gti')
  unless portal
    portal = User.new(login: 'portal-gti', firstname: 'Mesa de', lastname: 'Ayuda',
                      mail: 'portal@example.org', language: 'es')
    portal.password = SecureRandom.hex(24)
    portal.save!
  end
  rol = Role.find_or_create_by!(name: 'Recepción web') do |r|
    r.permissions = [:view_issues, :add_issues]
    r.issues_visibility = 'own'
  end
  unless Member.exists?(project_id: proyecto.id, user_id: portal.id)
    Member.create!(project: proyecto, user: portal, roles: [rol])
  end
  clave = ENV.fetch('API_KEY')
  portal.api_token.update!(value: clave) if portal.api_key != clave
  puts "Redmine #{Redmine::VERSION} | REST habilitada | #{proyecto.identifier} | ID #{proyecto.id}"
end
