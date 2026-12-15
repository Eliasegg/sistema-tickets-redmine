FROM redmine:6.1-trixie
RUN cat /etc/debian_version && dpkg --compare-versions "$(cat /etc/debian_version)" ge 13.2
COPY iniciar.rb /opt/iniciar.rb
CMD ["bundle","exec","bash","-c","ruby bin/rails runner /opt/iniciar.rb && exec ruby bin/rails server -b 0.0.0.0"]
