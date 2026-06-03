from flask import Flask, render_template, request, redirect, url_for, session, flash
from model import *
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
import csv


app = Flask(__name__)
app.secret_key = "project-secret-key"
app.config['SESSION_TYPE'] = 'filesystem'


app.config.from_object(__name__)
from flask_session import Session
Session(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db1.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
app.app_context().push()

with app.app_context():
    db.create_all()




@app.template_global()
def zip(*args):
    return __builtins__.zip(*args)



                                                # -----------------------------Routes----------------------------



# -----------------Admin Login --------------------------

@app.route('/')
def admin_login():
    return render_template('adminlogin.html')



@app.route('/',methods=['POST'])
def admin_login_post():
    username=request.form.get('username')
    password=request.form.get('password')
    if(not username or not password):
        flash('Please fill out all the details!','danger')
        return redirect(url_for('admin_login'))
    user=Admin.query.filter_by(username=username).first()
 
    if(not user):
        flash('Username not exists!','danger')
        return redirect(url_for('admin_login'))
    if(user.password!=password):
        flash('Incorrect password!','danger')
        return redirect(url_for('admin_login'))
    return redirect(url_for('admin_dash'))
    
    
@app.route('/admin/logout')
def admin_logout():
    return redirect(url_for('admin_login'))





# ---------------------Admin Dashboard --------------------------


@app.route('/admin_dash')

def admin_dash():
    services=Service.query.all()
    professionals=Professional.query.all()
    srqsts = ServiceRequest.query.all()
    request_info = []
    
    for request in srqsts:
        customer = Customer.query.get(request.customer_id)
        customer_name = customer.user_id if customer else "Unknown Customer"
        professional_name = ""
        if request.status == 'Approved' or 'Closed':
            professional = Professional.query.get(request.professional_id)
            if professional:
                professional_name = professional.fullname
        info = {
            'customer_name': customer_name,
            'professional_name': professional_name,
            'date': request.date_of_rqst,
            'status': request.status
        }
        request_info.append(info)
    return render_template('admindash.html',services=services,professionals=professionals,request_info=request_info)


@app.route('/admin_dash/summary')
def admin_summary():
    services=ServiceRequest.query.all()
    professionals=Professional.query.all()
    customers=Customer.query.all()
    
    summary={}
    for service in services:
        if service.status not in summary:
            summary[service.status]=0
    for service in services:
        summary[service.status]+=1
    status=[]
    status_count=[]
    for keys in summary:
        status.append(keys)
        status_count.append(summary[keys])
    
    summary2={}
    summary2['Professionals']=0
    summary2['Customers']=0
    for count in professionals:
        summary2['Professionals']+=1
    for count in customers:
        summary2['Customers']+=1
    tags=[]
    count=[]
    for key in summary2:
        tags.append(key)
        count.append(summary2[key])
    return render_template('adminsummary.html',status=status,status_count=status_count,tags=tags,count=count)


@app.route('/professional/<int:id>/approve', methods=['GET'])
def approve_professional(id):
    professional = Professional.query.get(id)
    if not professional:
        flash('Professional does not exist!','danger')
        return redirect(url_for('admin_dash'))
    professional.approved = True
    db.session.commit()
    flash('Professional approved successfully!','success')
    return redirect(url_for('admin_dash'))







# ---------------------Professional Register------------------------



@app.route('/professional_signup')
def proff_signup():
    services=Service.query.all()
    sname = Service.query.all()
    return render_template('professionalsignup.html',services=services,s_name=[names.name for names in sname])




@app.route('/professional_signup', methods=['POST'])
def proff_register():
    try:
        username = request.form.get('username')
        password = request.form.get('password')
        fullname = request.form.get('fullname')
        service = request.form.get('service') 
        exp = request.form.get('exp')
        address = request.form.get('address')
        pincode = request.form.get('pincode')
        description=request.form.get('desc')
        price=request.form.get('price')
        phone=request.form.get('phone')
        f=request.files['document']
        f.save('static/'+f.filename)
        
        if not all([username, password, fullname, service, exp, address, pincode]):
            flash('Please fill out all the required details!','danger')
            return redirect(url_for('proff_signup'))
        
        # If username exists
        user = Professional.query.filter_by(username=username).first()
        if user:
            flash('Username already exists!','danger')
            return redirect(url_for('proff_signup'))
        
        service_obj = Service.query.filter_by(name=service).first()
        if not service_obj:
            flash('Selected service is not valid!','danger')
            return redirect(url_for('proff_signup'))
            
        password_hash = generate_password_hash(password)
        new_proff = Professional(username=username,password_hash=password_hash,fullname=fullname,
            service_name=service,  
            description=description,
            price=price,
            sect=service_obj.id,   
            exp=exp,address=address,pincode=pincode,phone=phone)
        
        db.session.add(new_proff)
        db.session.commit()
        flash('Registration successful!','success')
        return redirect(url_for('proff_login'))
        
    except Exception as e:
        db.session.rollback()
        print(f"Error during registration: {str(e)}")
        flash(f'An error occurred during registration: {str(e)}','danger')
        return redirect(url_for('proff_signup'))


@app.route('/professional/<int:id>/block')
def block_professional(id):
    professional = Professional.query.get(id)
    if not professional:
        flash('Professional does not exist!','danger')
        return redirect(url_for('admin_dash'))
    
    professional.is_blocked = True
    db.session.commit()
    flash('Professional blocked successfully!','danger')
    return redirect(url_for('admin_dash'))

@app.route('/professional/<int:id>/unblock')
def unblock_professional(id):
    professional = Professional.query.get(id)
    if not professional:
        flash('Professional does not exist!','danger')
        return redirect(url_for('admin_dash'))
    
    professional.is_blocked = False
    db.session.commit()
    flash('Professional unblocked successfully!','success')
    return redirect(url_for('admin_dash'))



# ---------------------------Professional Login --------------------


@app.route('/proff_login')
def proff_login():
    return render_template('proff_login.html')

@app.route('/proff_login',methods=['POST'])
def proff_login_post():
    username=request.form.get('username')
    password=request.form.get('password')
    if(not username or not password):
        flash('Please fill out all the details!','danger')
        return redirect(url_for('proff_login'))
        
    user=Professional.query.filter_by(username=username).first()
 
    if(not user):
        flash('Username not exists!','danger')
        return redirect(url_for('proff_signup'))
    if user.is_blocked:
        flash('Your account has been blocked. Please contact admin.','danger')
        return redirect(url_for('proff_login'))
    if(not check_password_hash(user.password_hash,password)):
        flash('Incorrect password!','danger')
        return redirect(url_for('proff_login'))
    session['username']=username
    return redirect(url_for('proff_dash'))


@app.route('/proff_logout')
def proff_logout():
    return redirect(url_for('proff_login'))


# --------------------Professional Dashboard ----------------------


@app.route('/proff_dash')
def proff_dash():
    if 'username' not in session:
        flash('Please login first','danger')
        return redirect(url_for('proff_login'))
    professional = Professional.query.filter_by(username=session.get('username')).first()
    srqsts = professional.servicerequests
    
    # List to store customer details for each service request
    today_services = []
    closed_services=[]
    for request in srqsts:
        customer = Customer.query.get(request.customer_id)
        if customer and request.status!='Closed':
            service_info = {
                'request_id': request.customer_id,
                'customer_name': customer.fullname,
                'customer_phone': customer.phone,
                'customer_address': customer.address+' '+str(customer.pincode),
                'status': request.status
            }
            today_services.append(service_info)

    crqsts = professional.servicerequests
    all_closed_services_details=[]
    for request in crqsts:
        if(request.status=='Closed'):
            closed_services.append(request)
    for request in closed_services:
        customer2=Customer.query.get(request.customer_id)
        if customer:
            service_info={
                'request_id': request.customer_id,
                'customer_name': customer.fullname,
                'customer_phone': customer.phone,
                'customer_address': customer.address+' '+str(customer.pincode),
                'rating':request.rating
            }
            all_closed_services_details.append(service_info)


        
    
    return render_template('proff_dash.html', today_services=today_services,professional=professional
                           ,all_closed_services_details=all_closed_services_details)



@app.route('/add_rating/<int:request_id>/<int:professional_id>')
def add_rating(request_id,professional_id):
    service_request = ServiceRequest.query.get(request_id)
    professional_detail=Professional.query.get(professional_id)
    if not service_request:
        flash('Service request not found!','danger')
        return redirect(url_for('c_dash'))
    return render_template('add_rating.html', request_id=request_id,service_request=service_request,professional_detail=professional_detail)


@app.route('/add_rating/<int:request_id>/<int:professional_id>', methods=['POST'])
def add_rating_post(request_id,professional_id):
    rating = request.form.get('rating')
    comment = request.form.get('comment')
    
    if not rating:
        flash('Please provide a rating!','danger')
        return redirect(url_for('add_rating', request_id=request_id))
    
    service_request = ServiceRequest.query.get(request_id)
    if not service_request:
        flash('Service request not found!','danger')
        return redirect(url_for('c_dash'))
    
    service_request.rating = int(rating)
    service_request.rating_comment = comment
    db.session.commit()
    flash('Rating added successfully!','success')
    return redirect(url_for('view_service',id=service_request.professional_id))



@app.route('/proff_dash/approve_rqst/<int:professional_id>/<int:customer_id>')
def approve_rqst(professional_id, customer_id):
    current_rqst = ServiceRequest.query.filter_by(
        professional_id=professional_id,
        customer_id=customer_id
    ).first() 
    
    if current_rqst:
        current_rqst.status = 'Approved'  
        current_proff=Professional.query.get(professional_id)
        current_proff.is_available=False
        db.session.commit()
        flash('Service request approved successfully!','success')
    else:
        flash('Service request not found!','danger')
    return redirect(url_for('proff_dash'))





@app.route('/proff_dash/reject_rqst/<int:professional_id>/<int:customer_id>')
def reject_rqst(professional_id, customer_id):
    current_rqst = ServiceRequest.query.filter_by(
        professional_id=professional_id,
        customer_id=customer_id
    ).first()  
    
    if current_rqst:
        db.session.delete(current_rqst)
        db.session.commit()
        flash('Service request rejected successfully!','success')
    else:
        flash('Service request not found!','danger')
    return redirect(url_for('proff_dash'))




@app.route('/proff_dash/proff_prof')
def proff_prof():
    if 'username' not in session:
        flash('Please login first','danger')
        return redirect(url_for('proff_login'))
    professional = Professional.query.filter_by(username=session.get('username')).first()
    return render_template('proff_prof.html', professional=professional)




@app.route('/proff_dash/update_profile', methods=['POST'])
def proff_prof_update():
    if 'username' not in session:
        flash('Please login first','danger')
        return redirect(url_for('proff_login'))
    
    professional = Professional.query.filter_by(username=session.get('username')).first()
    if not professional:
        flash('Professional not found!','danger')
        return redirect(url_for('proff_login'))
    
    username = request.form.get('username')
    fullname = request.form.get('fullname')
    exp = request.form.get('exp')
    phone = request.form.get('phone')
    
    if not fullname or not exp or not phone:
        flash('Please fill out all the details!','danger')
        return redirect(url_for('proff_prof'))
    
    try:
        professional.username = username or professional.username
        professional.fullname = fullname
        professional.exp = int(exp)
        professional.phone = phone
        db.session.commit()
        flash('Profile updated successfully!','success')
        return redirect(url_for('proff_dash'))
    
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred while updating profile: {str(e)}','danger')
        return redirect(url_for('proff_prof'))



@app.route('/cust_dash/profile')
def cust_profile():
    current_cust=Customer.query.filter_by(is_loggedIn=True).first()
    return render_template('customer_prof.html',current_user=current_cust)


@app.route('/cust_dash/profile_update', methods=['POST'])
def cust_profile_update():
    if 'username' not in session:
        flash('Please login first','danger')
        return redirect(url_for('c_login'))
    
    current_cust=Customer.query.filter_by(is_loggedIn=True).first()
    if not current_cust:
        flash('Customer not found!','danger')
        return redirect(url_for('c_login'))
    
    fullname = request.form.get('fullname')
    address = request.form.get('address')
    pincode = request.form.get('pincode')
    phone = request.form.get('phone')
    
    if not fullname or not address or not pincode or not phone:
        flash('Please fill out all the details!','danger')
        return redirect(url_for('cust_profile'))
    
    try:
        current_cust.fullname = fullname
        current_cust.address = address
        current_cust.pincode = pincode
        current_cust.phone = phone
        db.session.commit()
        flash('Profile updated successfully!','success')
        return redirect(url_for('c_dash'))
    
    except Exception as e:
        db.session.rollback()
        flash(f'An error occurred while updating profile: {str(e)}','danger')
        return redirect(url_for('cust_profile'))

# ---------------------Customer Register------------------------



@app.route('/customer_signup')
def cust_signup():
    return render_template('customersignup.html')


@app.route('/customer_signup',methods=['POST'])
def cust_register():
    username=request.form.get('username')
    password=request.form.get('password')
    fullname=request.form.get('fullname')
    address=request.form.get('address')
    pincode=request.form.get('pincode')
    phone=request.form.get('phone')
    if(not username or not password):
        flash('Please fill out all the details!','danger')
        return redirect(url_for('cust_signup'))
    user=Admin.query.filter_by(username=username).first()
    if(user):
        flash('Username already exists!','danger')
        return redirect(url_for('cust_signup'))
    
    password_hash=generate_password_hash(password)
    new_cust=Customer(username=username,password_hash=password_hash,fullname=fullname,address=address,pincode=pincode,phone=phone)
    db.session.add(new_cust)
    db.session.commit()
    flash('You are registered successfully!','success')
    return redirect(url_for('c_login'))



# ---------------------Customer Login -------------------------------


@app.route('/c_login')
def c_login():
    return render_template('c_login.html')


@app.route('/c_login',methods=['POST'])
def c_login_post():
    username=request.form.get('username')
    password=request.form.get('password')

    if(not username or not password):
        flash('Please fill out all the details!','danger')
        return redirect(url_for('c_login'))
        
    user=Customer.query.filter_by(username=username).first()
    user.is_loggedIn=True
    db.session.commit()

    if(not user):
        flash('Username not exists!','danger')
        return redirect(url_for('cust_register'))
    if(not check_password_hash(user.password_hash,password)):
        flash('Incorrect password!','danger')
        return redirect(url_for('c_login'))
    return redirect(url_for('c_dash'))



@app.route('/logout')
def cust_logout():
    user=Customer.query.filter_by(is_loggedIn=True).first()
    user.is_loggedIn=False
    db.session.commit()
    return redirect(url_for('c_login'))




# ----------------------Customer Dashboard ---------------------------


@app.route('/c_dash')
def c_dash():
    services=Service.query.all()
    return render_template('cust_dash.html',services=services)



# ------------------- Add/Edit/Delete Service ------------------------


    
@app.route('/services/add')
def add_service():
    return render_template('add_service.html')



@app.route('/services/add',methods=['POST'])
def add_service_post():
    sname=request.form.get('sname')
    if not sname:
        flash('Please fill out all the details!','danger')
        return redirect(url_for('add_service'))
    desc=request.form.get('desc')
    price=request.form.get('price')
    time_required=request.form.get('time_required')
    service=Service(name=sname,price=price,description=desc,time_required=time_required)
    db.session.add(service)
    db.session.commit()
    flash('Service Created Successfully','success')
    return redirect(url_for('admin_dash'))


@app.route('/service/<int:id>/edit')
def edit_service(id):
    service=Service.query.get(id)
    if not service:
        flash('Service does not exists!','danger')
        return redirect(url_for('admin_dash'))
    return render_template('edit_service.html',service=service)


@app.route('/service/<int:id>/edit',methods=['POST'])
def edit_service_post(id):
    service=Service.query.get(id)
    if not service:
        flash('Service does not exists!','danger')
        return redirect(url_for('admin_dash'))
    name=request.form.get('sname')
    description=request.form.get('desc')
    price=request.form.get('price')
    if not name:
        flash('Please fill out all the fields!','danger')
        return redirect(url_for('edit_service',id=id))
    service.name=name
    service.price=price
    service.description=description
    db.session.commit()
    flash('Service updated successfully!','success')
    return redirect(url_for('admin_dash'))
    



@app.route('/service/<int:id>/delete')
def delete_service(id):
    service=Service.query.get(id)
    if not service:
        flash('Service does not exists!','danger')
        return redirect(url_for('admin_dash'))
    return render_template('delete_service.html',service=service)
    


@app.route('/service/<int:id>/delete',methods=['POST'])
def delete_service_post(id):
    service=Service.query.get(id)
    if not service:
        flash('Service does not exists!')
        return redirect(url_for('admin_dash'))
    db.session.delete(service)
    db.session.commit()
    flash('Service Deleted Successfully!','danger')
    return redirect(url_for('admin_dash'))



@app.route('/cust/<int:id>/view_services')
def view_service(id):
    
    professionals=Professional.query.filter_by(sect=id,approved=True,is_blocked=False).all()
    current_customer = Customer.query.filter_by(is_loggedIn=True).first()
    service_requests = ServiceRequest.query.filter_by(
        customer_id=current_customer.user_id,
        service_id=id
    ).all()

    all_rqst=ServiceRequest.query.filter_by(customer_id=current_customer.user_id).all()
    rqst_hist=[]
    hist={}
    
    for rqst in all_rqst:
        hist['id']=rqst.id
        hist['customer_id']=current_customer.user_id
        hist['professional_id']=rqst.professional_id
        hist['status']=rqst.status
        prof_detail=Professional.query.filter_by(user_id=rqst.professional_id).first()
        hist['professional_name']=prof_detail.fullname
        hist['service_name']=prof_detail.service_name
        hist['phone']=prof_detail.phone
        hist['date_of_comp']=rqst.date_of_comp
        rqst_hist.append(hist)
        hist={}

    return render_template('cust_dash_2.html',services=professionals,id=id,service_requests=service_requests,
       current_customer=current_customer,s_hist=rqst_hist)



@app.route('/cust/<int:srqst_id>/close_service')
def close_service(srqst_id):
    close_rqst=ServiceRequest.query.get(srqst_id)
    current_proff_id=close_rqst.professional_id
    current_proff=Professional.query.get(current_proff_id)
    current_proff.is_available=True
    close_rqst.status='Closed'
    close_rqst.date_of_comp=datetime.now().date()
    db.session.commit()
    return redirect(url_for('view_service',id=close_rqst.professional_id))
    

@app.route('/customer/book_service/<int:service_id>/<int:proff_id>')
def book_service(service_id,proff_id):
    current_proff=Professional.query.get(proff_id)
    if current_proff.is_available==True:
        cust=Customer.query.filter_by(is_loggedIn=True).first()
        cust_id=cust.user_id
        service_id=service_id
        proff_id=proff_id
        date_of_rqst=datetime.now().date()
        
        status='Requested'
        s_rqst=ServiceRequest(service_id=service_id,professional_id=proff_id,customer_id=cust_id,date_of_rqst=date_of_rqst,status=status)
        db.session.add(s_rqst)
        db.session.commit()
    else:
        flash('Professional Not Available!','danger')
    return redirect(url_for('view_service',id=service_id))







# --------------------------Edit/Delete Professional ---------------------------



@app.route('/professional/<int:id>/edit')
def edit_professional(id):
    professional=Professional.query.get(id)
    if not professional:
        flash('Professional does not exists!','danger')
        return redirect(url_for('admin_dash'))
    return render_template('admindash.html',professional=professional)






@app.route('/professional/<int:id>/delete')
def delete_proff(id):
    professional=Professional.query.get(id)
    if not professional:
        flash('Professional does not exists!','danger')
        return redirect(url_for('admin_dash'))
    return render_template('delete_proff.html',professional=professional)
    


@app.route('/professional/<int:id>/delete',methods=['POST'])
def delete_proff_post(id):
    professional=Professional.query.get(id)
    if not professional:
        flash('Professional does not exists!','danger')
        return redirect(url_for('admin_dash'))
    db.session.delete(professional)
    db.session.commit()
    flash('Professional Deleted Successfully!','danger')
    return redirect(url_for('admin_dash'))



# ----------------------------Search Functionalities-----------------------------

@app.route('/admin_dash/search')
def admin_search():
    return render_template('adminsearch.html')


@app.route('/proff_dash/search')
def proff_search():
    return render_template('proffsearch.html')


@app.route('/c_dash/search')
def cust_search():
    return render_template('custsearch.html')



@app.route('/proff_dash/requests')
def proff_requests():
    parameter=request.args.get('parameter','')
    query=request.args.get('query','')

    if parameter=='address' or parameter=='pincode':
        if 'username' not in session:
            flash('Please login first','danger')
            return redirect(url_for('proff_login'))
        professional = Professional.query.filter_by(username=session.get('username')).first()
        current_proff_id=professional.user_id

        if parameter=='address':
            customers=Customer.query.filter(Customer.address.ilike(f'%{query}%')).all()
        elif parameter=='pincode':
            customers=Customer.query.filter(Customer.pincode.ilike(f'%{query}%')).all()
        cust_ids=[]
        cust_objects=[]
        for cust in customers:
            cust_ids.append(cust.user_id)

        all_service_rqst=ServiceRequest.query.all()
        for ids in cust_ids:
            for rqst in all_service_rqst:
                if(rqst.professional_id==current_proff_id and ids==rqst.customer_id):
                    cust_objects.append(rqst)
        return render_template('proffsearch.html',parameter=parameter,query=query,cust_objects=cust_objects)
    
    elif parameter=='date':
        if 'username' not in session:
            flash('Please login first','danger')
            return redirect(url_for('proff_login'))
        professional = Professional.query.filter_by(username=session.get('username')).first()
        current_proff_id=professional.user_id

        all_rqst_on_date=ServiceRequest.query.filter(ServiceRequest.date_of_rqst.ilike(f'%{query}%')).all()
        cust_objects=[]
        for rqst in all_rqst_on_date:
            if rqst.professional_id==current_proff_id:
                cust_objects.append(rqst)
        return render_template('proffsearch.html',parameter=parameter,query=query,cust_objects=cust_objects)



@app.route('/admin_dash/requests')
def admin_requests():
    parameter=request.args.get('parameter','')
    query=request.args.get('query','')
    if parameter=='servicerequests':
        requests=ServiceRequest.query.filter(ServiceRequest.status.ilike(f'%{query}%')).all()
        return render_template('adminsearch.html',parameter=parameter,query=query,requests=requests)
    elif parameter=='professionals':
        professionals=Professional.query.all()
        return render_template('adminsearch.html',parameter=parameter,query=query,professionals=professionals)
    elif parameter=='customers':
        customers=Customer.query.all()
        return render_template('adminsearch.html',parameter=parameter,query=query,customers=customers)
    else:
        services=Service.query.all()
        return render_template('adminsearch.html',parameter=parameter,query=query,services=services)



@app.route('/c_dash/requests')
def cust_requests():
    parameter=request.args.get('parameter','')
    query=request.args.get('query','')
    if parameter=='servicename':
        services=Professional.query.filter(Professional.service_name.ilike(f'%{query}%')).all()
        return render_template('custsearch.html',parameter=parameter,query=query,services=services)
    elif parameter=='address':
        services=Professional.query.filter(Professional.address.ilike(f'%{query}%')).all()
        return render_template('custsearch.html',parameter=parameter,query=query,services=services)
    elif parameter=='pincode':
        services=Professional.query.filter(Professional.pincode.ilike(f'%{query}%')).all()
        return render_template('custsearch.html',parameter=parameter,query=query,services=services)
    else:
        return render_template('custsearch.html')

    

@app.template_filter('get_service')
def get_service(service_id):
    return Service.query.get(service_id)

@app.template_filter('get_customer')
def get_customer(customer_id):
    return Customer.query.get(customer_id)

@app.template_filter('get_professional')
def get_professional(professional_id):
    return Professional.query.get(professional_id)









if __name__=='__main__':
    app.run(debug=True)